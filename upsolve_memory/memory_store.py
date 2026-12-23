"""Local stand-in for the Meko context layer.

The interface deliberately mirrors the Meko MCP tools named in the
ContextCon prep notes (conversation_create / add_message, memory_add /
search / promote, knowledgebase_upload_document / search, artifact_put /
get, context_search) so the Cloud client can replace this class without
touching agent logic.  No network, no API key, no paid service.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


def estimate_tokens(text: str) -> int:
    """Rough, deterministic token estimate (chars / 4)."""
    return max(1, (len(text) + 3) // 4)


def _terms(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_]+", text.lower()))


@dataclass
class Memory:
    id: int
    text: str
    tags: tuple[str, ...]
    owner: str
    shared: bool = False


@dataclass
class LocalMemoryStore:
    """In-memory datapack: conversations, memory, knowledge, artifacts."""

    conversations: dict[int, list[dict]] = field(default_factory=dict)
    memories: list[Memory] = field(default_factory=list)
    knowledge: list[dict] = field(default_factory=list)
    artifacts: dict[str, str] = field(default_factory=dict)
    decision_traces: list[dict] = field(default_factory=list)
    _next_id: int = 1

    def _id(self) -> int:
        i, self._next_id = self._next_id, self._next_id + 1
        return i

    # --- conversations -------------------------------------------------
    def conversation_create(self, title: str) -> int:
        cid = self._id()
        self.conversations[cid] = [{"role": "system", "content": title}]
        return cid

    def conversation_add_message(self, cid: int, role: str, content: str,
                                 reasoning: str = "") -> None:
        self.conversations[cid].append({"role": role, "content": content})
        if reasoning:
            self.decision_traces.append(
                {"conversation": cid, "role": role, "reasoning": reasoning,
                 "tokens": estimate_tokens(content + reasoning)})

    # --- memory ---------------------------------------------------------
    def memory_add(self, text: str, tags: tuple[str, ...], owner: str) -> int:
        m = Memory(self._id(), text, tags, owner)
        self.memories.append(m)
        return m.id

    def memory_promote(self, memory_id: int) -> None:
        """Private -> shared collective memory (Meko: owner/maintainer)."""
        for m in self.memories:
            if m.id == memory_id:
                m.shared = True
                return
        raise KeyError(memory_id)

    def memory_search_scored(self, query: str, *, shared_only: bool = False):
        """[(coverage, memory)] ranked; coverage = IDF-weighted share of
        query terms the lesson matches (0..1). The relevance gate in
        agents.py thresholds this before injecting a lesson."""
        import math
        from collections import Counter
        q = _terms(query)
        pool = [m for m in self.memories if not shared_only or m.shared]
        df: Counter = Counter()
        doc_terms = []
        for m in pool:
            terms = _terms(m.text) | set(m.tags)
            doc_terms.append(terms); df.update(terms)
        n = len(pool)
        weight = {t: math.log((n + 1) / (df[t] + 1)) + 1.0 for t in q}
        total = sum(weight.values()) or 1.0
        scored = []
        for m, terms in zip(pool, doc_terms):
            cov = sum(weight[t] for t in q & terms) / total
            if cov:
                scored.append((cov, m))
        return sorted(scored, key=lambda x: -x[0])

    def memory_search(self, query: str, *, shared_only: bool = False) -> list[Memory]:
        """IDF-weighted term overlap: rare, discriminative terms (the
        root-cause vocabulary) outweigh generic words shared by many
        lessons.  Local mirror of the ranking Meko's hybrid search does
        server-side; see robustness.py for the noisy-datapack numbers."""
        import math
        from collections import Counter
        q = _terms(query)
        pool = [m for m in self.memories
                if not shared_only or m.shared]
        df: Counter = Counter()
        doc_terms = []
        for m in pool:
            terms = _terms(m.text) | set(m.tags)
            doc_terms.append(terms)
            df.update(terms)
        n = len(pool)
        scored = []
        for m, terms in zip(pool, doc_terms):
            score = sum(math.log((n + 1) / (df[t] + 1)) + 1.0
                        for t in q & terms)
            if score:
                scored.append((score, m))
        return [m for _, m in sorted(scored, key=lambda x: -x[0])]

    # --- knowledgebase --------------------------------------------------
    def knowledgebase_upload_document(self, title: str, body: str) -> None:
        self.knowledge.append({"title": title, "body": body})

    def knowledgebase_search(self, query: str, limit: int = 2) -> list[dict]:
        """Ranked by term overlap, top-`limit` only — a retrieval slice,
        not every doc sharing one common word."""
        q = _terms(query)
        scored = [(len(q & _terms(d["title"] + " " + d["body"])), i, d)
                  for i, d in enumerate(self.knowledge)]
        ranked = sorted((s for s in scored if s[0]),
                        key=lambda s: (-s[0], s[1]))
        return [d for _, _, d in ranked[:limit]]

    # --- artifacts --------------------------------------------------------
    def artifact_put(self, name: str, content: str) -> None:
        self.artifacts[name] = content

    def artifact_get(self, name: str) -> str:
        return self.artifacts[name]

    # --- unified retrieval ------------------------------------------------
    def context_search(self, query: str) -> dict:
        """One call, three buckets — the slice an agent actually receives."""
        memories = self.memory_search(query, shared_only=True)
        docs = self.knowledgebase_search(query)
        slice_text = "\n".join([m.text for m in memories]
                               + [d["body"] for d in docs])
        return {"memories": memories, "knowledge": docs,
                "slice_tokens": estimate_tokens(slice_text) if slice_text else 0}

    def full_context_tokens(self) -> int:
        """Baseline: stuffing the whole datapack into the prompt."""
        parts = [msg["content"] for msgs in self.conversations.values()
                 for msg in msgs]
        parts += [m.text for m in self.memories]
        parts += [d["title"] + d["body"] for d in self.knowledge]
        parts += list(self.artifacts.values())
        return estimate_tokens("\n".join(parts))
