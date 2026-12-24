"""Meko Cloud backend for the Upsolve Memory context layer.

Same interface as LocalMemoryStore, backed by the real Meko MCP server
through the custom.meko connector helper
(path overridable via the MEKO_HELPER env var).  The helper
holds no credential itself; Muse swaps the surrogate for the real
API key only on approved requests to mcp.mekodata.ai.

Quota discipline: the Free tier does not renew, so every call is
counted in ``self.call_counts`` and nothing here retries.  Knowledge
base documents stay local in this backend (KB uploads/searches have
their own small quota); conversations, memory, promote, context
search and artifacts go to Cloud.
"""
from __future__ import annotations

import base64
import json
import math
import os
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from .memory_store import Memory, estimate_tokens

DEFAULT_HELPER = Path(os.environ.get(
    "MEKO_HELPER",
    str(Path.home() / "workspace/custom-connectors"
        / "custom.meko/bin/client.py")))
FAMILY_PREFIX = re.compile(r"^\[upsolve-memory family=([a-z0-9_]+)\]\s*")


def _parse_result(stdout: str):
    """MCP tool result -> parsed JSON payload when possible."""
    outer = json.loads(stdout)
    if outer.get("isError"):
        raise RuntimeError(f"Meko tool error: {stdout[:500]}")
    texts = [c.get("text", "") for c in outer.get("content", [])
             if c.get("type") == "text"]
    joined = "\n".join(texts)
    try:
        return json.loads(joined)
    except (ValueError, TypeError):
        return joined


class MekoMemoryStore:
    """Cloud datapack with the LocalMemoryStore interface.

    ``runner`` is injectable for tests: runner(tool, arguments) -> payload.
    The default runner shells out to the connector helper once per call.
    """

    def __init__(self, *, helper: Path = DEFAULT_HELPER,
                 agent_id: str = "muse:contextcon",
                 datapack_id: str | None = None, runner=None,
                 conversation_id: str | None = None):
        self.helper = helper
        self.agent_id = agent_id
        self.datapack_id = datapack_id
        self._runner = runner or self._subprocess_runner
        self.call_counts: Counter = Counter()
        self.memories: list[Memory] = []      # in-process mirror for Coach
        self.knowledge: list[dict] = []       # local-only, see module doc
        self.artifacts: dict[str, str] = {}   # name -> content_hash
        self.decision_traces: list[dict] = []
        # Pre-set for read-only recall: reusing an existing conversation
        # avoids a conversation_create write.
        self._conversation_id: str | None = conversation_id

    # --- transport -----------------------------------------------------
    def _subprocess_runner(self, tool: str, arguments: dict):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".json", delete=False) as f:
            json.dump(arguments, f)
            args_file = f.name
        try:
            proc = subprocess.run(
                ["python3", str(self.helper), "call-tool",
                 "--name", tool, "--arguments-file", args_file],
                capture_output=True, text=True, timeout=120)
        finally:
            Path(args_file).unlink(missing_ok=True)
        if proc.returncode != 0:
            raise RuntimeError(
                f"Meko {tool} failed rc={proc.returncode}: "
                f"{proc.stderr.strip()[:300]}")
        return _parse_result(proc.stdout)

    def _call(self, tool: str, arguments: dict):
        if self.datapack_id and "datapack_id" not in arguments:
            arguments = {**arguments, "datapack_id": self.datapack_id}
        self.call_counts[tool] += 1
        return self._runner(tool, arguments)

    def _require_conversation(self) -> str:
        if not self._conversation_id:
            self.conversation_create("Upsolve Memory session")
        return self._conversation_id

    # --- datapack --------------------------------------------------------
    def datapack_list(self) -> list[dict]:
        cid = self._require_conversation()
        result = self._call("datapack_list", {"conversation_id": cid})
        return result if isinstance(result, list) else []

    # --- conversations ---------------------------------------------------
    def conversation_create(self, title: str) -> str:
        result = self._call("conversation_create", {
            "agent_id": self.agent_id, "title": title})
        cid = result["id"] if isinstance(result, dict) else str(result)
        self._conversation_id = cid
        return cid

    def conversation_add_message(self, cid: str, role: str, content: str,
                                 reasoning: str = "") -> None:
        args = {"conversation_id": cid, "agent_id": self.agent_id,
                "input": f"[{role}] attempt", "output": content}
        if reasoning:
            args["reasoning"] = reasoning
            self.decision_traces.append(
                {"conversation": cid, "role": role, "reasoning": reasoning,
                 "tokens": estimate_tokens(content + reasoning)})
        self._call("conversation_add_message", args)

    # --- memory ------------------------------------------------------------
    def memory_add(self, text: str, tags: tuple[str, ...], owner: str) -> str:
        family = tags[0] if tags else "general"
        result = self._call("memory_add", {
            "text": f"[upsolve-memory family={family}] {text}",
            "conversation_id": self._require_conversation(),
            "agent_id": f"upsolve:{owner}",
            "metadata": json.dumps({"project": "upsolve-memory",
                                    "family": family,
                                    "tags": list(tags), "owner": owner})})
        mid = ""
        if isinstance(result, dict):
            mid = str(result.get("id") or result.get("memory_id") or "")
            if not mid:  # mem0-style {"results": [{"id": ...}]}
                rows = result.get("results") or result.get("memories") or []
                if rows and isinstance(rows[0], dict):
                    mid = str(rows[0].get("id") or "")
        self.memories.append(Memory(mid or f"local-{len(self.memories)}",
                                    text, tags, owner))
        return mid

    def memory_promote(self, memory_id) -> None:
        """Private -> shared collective memory (owner/maintainer only)."""
        ids = [memory_id] if isinstance(memory_id, str) else list(memory_id)
        self._call("memory_promote", {
            "conversation_id": self._require_conversation(),
            "memory_ids": ids, "agent_id": "upsolve:reviewer"})
        for m in self.memories:
            if m.id in ids:
                m.shared = True

    @staticmethod
    def _to_memory(item: dict) -> Memory:
        text = (item.get("chunk_text") or item.get("text")
                or item.get("data") or item.get("memory")
                or item.get("content", ""))
        match = FAMILY_PREFIX.match(text)
        family = match.group(1) if match else "general"
        if match:
            text = text[match.end():]
        return Memory(str(item.get("id", "")), text, (family,),
                      item.get("agent_id", ""), shared=True)

    def memory_search(self, query: str, *, shared_only: bool = False
                      ) -> list[Memory]:
        result = self._call("memory_search", {
            "query": query,
            "conversation_id": self._require_conversation(),
            "agent_id": "upsolve:solver", "limit": 5})
        items = result if isinstance(result, list) else \
            result.get("results", []) if isinstance(result, dict) else []
        if isinstance(items, dict):
            items = items.get("memory", [])
        return [self._to_memory(i) for i in items if isinstance(i, dict)]

    # --- knowledgebase (local mirror; Cloud KB quota kept in reserve) -----
    def knowledgebase_upload_document(self, title: str, body: str) -> None:
        self.knowledge.append({"title": title, "body": body})

    def knowledgebase_search(self, query: str) -> list[dict]:
        terms = set(re.findall(r"[a-z0-9_]+", query.lower()))
        return [d for d in self.knowledge
                if terms & set(re.findall(
                    r"[a-z0-9_]+", (d["title"] + " " + d["body"]).lower()))]

    # --- artifacts ---------------------------------------------------------
    def artifact_put(self, name: str, content: str) -> str:
        result = self._call("artifact_put", {
            "filename": Path(name).name,
            "content_base64": base64.b64encode(
                content.encode()).decode(),
            "content_type": "text/x-python" if name.endswith(".py")
                            else "text/plain",
            "conversation_id": self._require_conversation(),
            "agent_id": self.agent_id})
        content_hash = ""
        if isinstance(result, dict):
            content_hash = str(result.get("content_hash")
                               or result.get("hash") or "")
        self.artifacts[name] = content_hash
        return content_hash

    def artifact_get(self, name: str) -> str:
        result = self._call("artifact_get", {
            "content_hash": self.artifacts[name],
            "conversation_id": self._require_conversation(),
            "agent_id": self.agent_id})
        if isinstance(result, dict):
            encoded = result.get("content_base64") or ""
            if encoded:
                return base64.b64decode(encoded).decode()
            return str(result.get("content", ""))
        return str(result)

    # --- unified retrieval ---------------------------------------------------
    def preload_promoted(self) -> list[Memory]:
        """Fallback: list promoted shared memories directly.

        Verified 2026-12-21: memory_promote moves a memory out of the
        private mem0 store into the datapack knowledge base, so
        memory_search no longer finds it; knowledgebase_search does,
        and memory_get_all(promoted=True) lists it.  Preload is the
        deterministic fallback if KB indexing lags.
        """
        result = self._call("memory_get_all", {
            "conversation_id": self._require_conversation(),
            "promoted": True, "page_size": 100})
        items = []
        if isinstance(result, dict):
            items = (result.get("promoted_memories")
                     or result.get("results") or [])
        elif isinstance(result, list):
            items = result
        memories = [self._to_memory(i) for i in items
                    if isinstance(i, dict)]
        known = {m.id for m in self.memories}
        self.memories += [m for m in memories if m.id not in known]
        return memories

    def context_search(self, query: str) -> dict:
        """Shared-memory recall via the knowledge base bucket.

        Promoted lessons live in the KB (see preload_promoted), so
        this searches knowledgebase_search first and falls back to a
        promoted preload filtered locally when the KB returns nothing.
        """
        result = self._call("knowledgebase_search", {
            "query": query,
            "conversation_id": self._require_conversation(),
            "agent_id": "upsolve:solver", "limit": 5})
        items = []
        if isinstance(result, dict):
            items = result.get("results") or []
        elif isinstance(result, list):
            items = result
        memories = [self._to_memory(i) for i in items
                    if isinstance(i, dict)]
        source = "knowledgebase_search"
        if not memories:
            terms = set(re.findall(r"[a-z0-9_]+", query.lower()))
            memories = [m for m in self.preload_promoted()
                        if terms & set(re.findall(
                            r"[a-z0-9_]+",
                            (m.text + " " + " ".join(m.tags)).lower()))]
            source = "preload_promoted_fallback"
        slice_text = "\n".join(m.text for m in memories)
        return {"memories": memories, "knowledge": [],
                "slice_tokens": estimate_tokens(slice_text)
                if slice_text else 0, "source": source, "raw": result}

    def memory_search_scored(self, query: str, *,
                             shared_only: bool = False):
        """[(coverage, memory)] — same interface as LocalMemoryStore,
        so agents.relevance_gate works unchanged on the Cloud backend.

        Candidates come from context_search (promoted lessons live in
        the KB; see preload_promoted). Coverage is then computed
        locally with the same IDF-weighted symptom-term formula as
        the local store, over the returned candidate slice only:
        Meko's server-side hybrid ranking is opaque and returns no
        per-term coverage, and a runner-up outside the returned slice
        cannot be seen, so the gate's margin check is optimistic
        here. shared_only is accepted for interface parity; KB recall
        is shared memory by construction. One context_search call
        (plus a preload fallback call only if the KB returns
        nothing); no writes beyond the conversation the caller
        already holds (pass conversation_id=... to avoid creating
        one)."""
        ctx = self.context_search(query)
        memories = ctx["memories"]
        q = set(re.findall(r"[a-z0-9_]+", query.lower()))
        if not memories or not q:
            return []
        from collections import Counter
        df: Counter = Counter()
        doc_terms = []
        for m in memories:
            terms = set(re.findall(r"[a-z0-9_]+", m.text.lower())) | set(m.tags)
            doc_terms.append(terms)
            df.update(terms)
        n = len(memories)
        weight = {t: math.log((n + 1) / (df[t] + 1)) + 1.0 for t in q}
        total = sum(weight.values()) or 1.0
        scored = []
        seen = set()
        for m, terms in zip(memories, doc_terms):
            key = (m.id, m.text)
            if key in seen:
                continue
            seen.add(key)
            cov = sum(weight[t] for t in q & terms) / total
            if cov:
                scored.append((cov, m))
        return sorted(scored, key=lambda x: -x[0])

    def track_token_usage(self, name: str, input_tokens: int,
                          output_tokens: int) -> None:
        self._call("track_token_usage", {
            "conversation_id": self._require_conversation(),
            "name": name, "input_tokens": input_tokens,
            "output_tokens": output_tokens, "model": "deterministic-local"})
