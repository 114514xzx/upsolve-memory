#!/usr/bin/env python3
"""Meko Cloud seed for the Upsolve Memory datapack.

First run completed 2026-12-21: KB_CHECKLISTS.md uploaded and indexed
(COMPLETED), the then-new 3 family lessons added+promoted, recall
3/3 HIT; together with the first five, 8 lessons are in Cloud.
cloud_seed_report.json records that run and the guard below refuses
to re-run writes without --force.

Round 2 completed 2026-12-21 evening: 12-checklist KB indexed
(COMPLETED, 13 chunks), 4 lessons added+promoted, recall 4/4;
12 lessons then in Cloud. Round 3 completed 2026-12-22: the
20-checklist KB_CHECKLISTS.md is in Cloud (already_uploaded on
re-check), the 8 newest lessons added+promoted (the 12 already in
Cloud never rewritten), recall verified 8/8. All 20 lessons are now
in Cloud; do not re-run writes without a new family. Offline plan
check (no Cloud calls):
  python3 cloud_seed.py --plan

What it does, in order, with hard quota caps:
1. list-tools (no quota): report Postgres/structured-stats tools by
   name WITHOUT calling them (not allowlisted; checked 2026-12-21:
   no raw SQL tool exists, candidates are project_stats and the
   selflearning_* family).
2. conversation_create x1.
3. knowledgebase_upload_document x1 via presigned S3 POST + status
   polling (already_uploaded=true skips the POST).
4. memory_add x8 + memory_promote x1 (batched ids): newest lessons.
5. knowledgebase_search: verify recall for the new families (one
   search each, one retry each if missed; hard cap 10 searches).
6. Writes cloud_seed_report.json.

No new datapack, no deletes, no card, no submission.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from upsolve_memory.meko_store import DEFAULT_HELPER, MekoMemoryStore
from upsolve_memory.problems import FAMILIES, LESSONS

DATAPACK_ID = os.environ.get("MEKO_DATAPACK_ID", "")  # set before --execute
NEW_FAMILIES = ["monotonic_stack_next_greater", "heap_kth_index",
                "anagram_frequency_counts", "grid_boundary_neighbors",
                "dsu_root_finding", "xor_prefix_range",
                "sort_tiebreak_order", "floor_division_negative"]
MAX_SEARCHES = 10
HERE = Path(__file__).resolve().parent
REPORT = HERE / "cloud_seed_report.json"


def list_tools() -> list[dict]:
    proc = subprocess.run(
        ["python3", str(DEFAULT_HELPER), "list-tools"],
        capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"list-tools failed: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout).get("tools", [])


def report_postgres_tools(tools: list[dict]) -> list[dict]:
    keys = ("postgres", "sql", "table", "structured", "stats", "query")
    hits = [{"name": t["name"],
             "description": (t.get("description") or "")[:300]}
            for t in tools
            if any(k in t["name"].lower() for k in keys)]
    print("[TOOLS] Postgres/structured-stats candidates (not called):")
    for h in hits or [{"name": "(none)", "description": ""}]:
        print(f"  - {h['name']}: {h['description']}")
    return hits


def upload_kb_document(store, conversation_id: str) -> dict:
    """Presigned S3 upload of KB_CHECKLISTS.md + status polling.

    knowledgebase_upload_document only issues a presigned URL; the file
    bytes go in a multipart POST (fields in order, file last), then
    knowledgebase_document_status is polled with the returned key.
    already_uploaded=true means identical content is already indexed or
    queued: skip the POST.
    """
    path = HERE / "KB_CHECKLISTS.md"
    data = path.read_bytes()
    args = {
        "filename": path.name,
        "size": len(data),
        "content_hash": hashlib.sha256(data).hexdigest(),
        "conversation_id": conversation_id,
        "content_head_base64": base64.b64encode(data[:3072]).decode(),
        "agent_id": "muse:contextcon",
    }
    result = store._call("knowledgebase_upload_document", args)
    if not isinstance(result, dict):
        raise RuntimeError(f"unexpected upload response: {str(result)[:300]}")
    print(f"[UPLOAD] presign response keys={sorted(result)} "
          f"already_uploaded={result.get('already_uploaded')}")
    if result.get("already_uploaded"):
        return {"already_uploaded": True, "key": result.get("key", ""),
                "status": "skipped (identical content already present)"}
    url, fields, key = result.get("url"), result.get("fields") or {}, result.get("key", "")
    if not url:
        raise RuntimeError(f"no presigned url in response: {str(result)[:300]}")

    print(f"[UPLOAD] fields order={list(fields)} url_host="
          f"{urllib.request.urlparse(url).hostname}")
    # curl multipart per tool docs; config via stdin so presigned field
    # values never land in argv or on disk. Fields in order, file last.
    def esc(v: str) -> str:
        return str(v).replace("\\", "\\\\").replace('"', '\\"')
    config = [f'url = "{esc(url)}"', 'silent', 'show-error',
              'max-time = 60', 'write-out = "\nHTTP:%{http_code}"',
              'user-agent = "meko-mcp-installer/1.0"']
    config += [f'form = "{esc(k)}={esc(v)}"' for k, v in fields.items()]
    config.append(f'form = "file=@{esc(str(path))};type=text/markdown"')
    proc = subprocess.run(["curl", "-K", "-"], input="\n".join(config),
                          capture_output=True, text=True, timeout=90)
    out = proc.stdout.strip()
    http_status = int(out.rsplit("HTTP:", 1)[-1]) if "HTTP:" in out else 0
    if proc.returncode != 0 or http_status == 0 or http_status >= 300:
        raise RuntimeError(f"S3 POST curl rc={proc.returncode} "
                           f"http={http_status} body={out[:500]} "
                           f"err={proc.stderr.strip()[:200]}")
    print(f"[UPLOAD] S3 POST http={http_status} key={key}")

    status, polls = {}, 0
    terminal = {"indexed", "completed", "complete", "ready", "done",
                "failed", "error", "indexing_failed"}
    for polls in range(1, 13):  # ~10s apart, up to ~2 minutes
        time.sleep(10)
        status = store._call("knowledgebase_document_status", {
            "document_key": key, "conversation_id": conversation_id,
            "agent_id": "muse:contextcon"})
        state = str((status or {}).get("state") or
                    (status or {}).get("status") or "").lower()
        print(f"[UPLOAD] status poll {polls}: {str(status)[:200]}")
        if state in terminal:
            break
    return {"already_uploaded": False, "key": key, "http_status": http_status,
            "status_polls": polls, "final_status": status}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true",
                        help="actually write to Meko Cloud (default: plan)")
    parser.add_argument("--plan", action="store_true",
                        help="offline plan only, zero Cloud calls")
    parser.add_argument("--force", action="store_true",
                        help="re-run writes despite a completed report")
    opts = parser.parse_args()

    if opts.plan:
        kb = HERE / "KB_CHECKLISTS.md"
        print(f"[PLAN offline] all 20 lessons already in Cloud (round 3 done); KB_CHECKLISTS.md {kb.stat().st_size} bytes, "
              f"memory_add x{len(NEW_FAMILIES)} {NEW_FAMILIES}, "
              f"memory_promote x1, knowledgebase_search <= {MAX_SEARCHES}. "
              "Needs upload approval; run --force --execute to seed.")
        return 0
    if REPORT.exists() and not opts.force:
        prior = json.loads(REPORT.read_text())
        if prior.get("writes_completed"):
            print(f"Refusing: {REPORT.name} shows writes already done; "
                  "use --force only if duplicates are intended.")
            return 1

    tools = list_tools()
    print(f"[TOOLS] {len(tools)} tools listed")
    postgres_tools = report_postgres_tools(tools)

    if not opts.execute:
        print("[PLAN] dry run: would upload KB_CHECKLISTS.md x1, "
              f"memory_add x{len(NEW_FAMILIES)} ({NEW_FAMILIES}), "
              "memory_promote x1, knowledgebase_search "
              f"<= {MAX_SEARCHES}. Re-run with --execute.")
        return 0

    store = MekoMemoryStore(datapack_id=DATAPACK_ID)
    cid = store.conversation_create("Upsolve Memory seed: 12 families")
    upload_result = upload_kb_document(store, cid)
    print(f"[UPLOAD] {str(upload_result)[:300]}")

    memory_ids = {}
    for family in NEW_FAMILIES:
        memory_ids[family] = store.memory_add(
            LESSONS[family], tags=(family,), owner="reviewer")
    store.memory_promote([m for m in memory_ids.values() if m])
    print(f"[MEMORY] added+promoted {memory_ids}")

    searches = 0
    recall = {}
    for family in NEW_FAMILIES:
        query = FAMILIES[family][1].search_query
        hit, chunks = False, []
        for _attempt in range(2):  # one retry, within the cap
            if searches >= MAX_SEARCHES:
                break
            searches += 1
            result = store._call("knowledgebase_search", {
                "query": query, "conversation_id": cid,
                "agent_id": "upsolve:solver", "limit": 5,
                "datapack_id": DATAPACK_ID})
            items = (result.get("results") or []) if isinstance(
                result, dict) else result or []
            chunks = [str(i.get("chunk_text") or i.get("text") or "")
                      for i in items if isinstance(i, dict)]
            hit = any(f"family={family}" in c for c in chunks)
            if hit:
                break
        recall[family] = {"query": query, "hit": hit,
                          "top_chunk": chunks[0][:200] if chunks else ""}
        print(f"[RECALL] {family}: {'HIT' if hit else 'MISS'}")

    report = {
        "writes_completed": True,
        "datapack_id": DATAPACK_ID,
        "conversation_id": cid,
        "upload_result": str(upload_result)[:500],
        "memory_ids": memory_ids,
        "recall": recall,
        "search_calls": searches,
        "call_counts": dict(store.call_counts),
        "postgres_tools": postgres_tools,
    }
    REPORT.write_text(json.dumps(report, indent=2))
    print(f"[DONE] searches={searches} calls={dict(store.call_counts)} "
          f"report={REPORT.name}")
    return 0 if sum(r["hit"] for r in recall.values()) >= 2 else 2


if __name__ == "__main__":
    sys.exit(main())
