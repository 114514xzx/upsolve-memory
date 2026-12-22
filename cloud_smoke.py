#!/usr/bin/env python3
"""One small real run against Meko Cloud. Quota-sparing by design:

1 conversation_create + 1 datapack_list + 1 conversation_add_message
(decision trace) + 5 memory_add (one lesson per family)
+ 1 memory_promote (all five) + 2 context_search (recall check)
+ 1 artifact_put + 1 artifact_get + 1 track_token_usage.
No retries, no new datapack, no deletes.  Writes a JSON report
(no secrets) next to this file.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from upsolve_memory.meko_store import MekoMemoryStore
from upsolve_memory.problems import FAMILIES, INSERT, LESSONS

QUERIES = {
    "inclusive_endpoints": INSERT.search_query or
    "inclusive interval endpoints touching merge",
    "knapsack_item_reuse": "knapsack item reuse reverse iteration capacity",
}


def main() -> None:
    store = MekoMemoryStore()
    report: dict = {"started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}

    cid = store.conversation_create("Upsolve Memory cloud smoke 2026-12-21")
    report["conversation_id"] = cid

    packs = store.datapack_list()
    report["datapacks"] = [
        {"name": p.get("datapack_name"), "grant": p.get("grant")}
        for p in packs]
    if packs:
        store.datapack_id = packs[0].get("datapack_id")

    store.conversation_add_message(
        cid, "reviewer",
        "Seeded 5 root-cause lessons from failed training attempts.",
        reasoning="Each lesson is family-level, not a typo; promote all "
                  "five so every future Solver inherits the fixes.")

    memory_ids = {}
    for family in FAMILIES:
        memory_ids[family] = store.memory_add(
            LESSONS[family], tags=(family,), owner="reviewer")
    report["memory_ids"] = memory_ids

    ids = [mid for mid in memory_ids.values() if mid]
    if ids:
        store.memory_promote(ids)
        report["promoted"] = len(ids)
    else:
        report["promoted"] = 0
        report["promote_skipped"] = "memory_add returned no ids"

    # Indexing may lag a moment; one short pause beats burning searches.
    time.sleep(5)
    recall = {}
    for family, query in QUERIES.items():
        ctx = store.context_search(query)
        recall[family] = {
            "query": query,
            "recalled_families": [m.tags[0] for m in ctx["memories"]],
            "hit": any(m.tags[0] == family for m in ctx["memories"]),
            "slice_tokens_est": ctx["slice_tokens"],
        }
    report["recall"] = recall

    digest = store.artifact_put(
        "solution/insert-interval/memory.py", INSERT.guarded_code)
    report["artifact_hash"] = digest
    if digest:
        fetched = store.artifact_get("solution/insert-interval/memory.py")
        report["artifact_round_trip"] = fetched == INSERT.guarded_code

    store.track_token_usage("cloud-smoke slice", input_tokens=115,
                            output_tokens=0)
    report["call_counts"] = dict(store.call_counts)
    report["total_calls"] = sum(store.call_counts.values())

    out = Path(__file__).with_name("cloud_smoke_report.json")
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
