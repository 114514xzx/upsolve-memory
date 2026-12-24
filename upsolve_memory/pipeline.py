"""End-to-end three-agent pipeline, local + Cloud hybrid.

Local leg: full Solver/Reviewer/Coach loop per family with expanded
metrics (attempts, traces, artifacts, token slice vs full context,
coach plan size).  Cloud leg: read-only recall check against the
already-promoted lessons in the default datapack via
knowledgebase_search (promote moves memories into the KB), no new
writes, so quota cost is one KB search per family checked.
"""
from __future__ import annotations

import json
import os

from .agents import Coach, Reviewer, Solver, seed_knowledge
from .benchmark import run_benchmark
from .memory_store import LocalMemoryStore
from .problems import FAMILIES
from .selflearning import run_selflearning
from .stats import format_stats, summarize


def run_local_pipeline() -> dict:
    bench = run_benchmark()
    # One shared datapack across families for the Coach view.
    store = LocalMemoryStore()
    seed_knowledge(store)
    attempts = []
    records = []
    for family, (train, transfer) in FAMILIES.items():
        first = Solver(store).attempt(train, use_memory=False)
        records.append({"family": family, "problem": train.id,
                        "mode": "train", "passed": first["passed"]})
        Reviewer(store).review_failure(train, first)
        for mode, use_memory in (("transfer_off", False),
                                 ("transfer_on", True)):
            attempt = Solver(store).attempt(transfer,
                                            use_memory=use_memory)
            attempts.append(attempt)
            records.append({"family": family, "problem": transfer.id,
                            "mode": mode, "passed": attempt["passed"]})
    plan = Coach(store).upsolve_plan()
    return {
        "benchmark": {k: v for k, v in bench.items() if k != "rows"},
        "rows": bench["rows"],
        "stats": summarize(records, bench),
        "selflearning": {k: v for k, v in run_selflearning().items()
                         if k != "rows"},
        "shared_datapack": {
            "attempts": len(attempts),
            "transfer_off_pass": sum(
                1 for a in attempts if not a["used_memory"] and a["passed"]),
            "transfer_on_pass": sum(
                1 for a in attempts if a["used_memory"] and a["passed"]),
            "shared_lessons": sum(1 for m in store.memories if m.shared),
            "decision_traces": len(store.decision_traces),
            "artifacts": len(store.artifacts),
            "coach_plan_items": len(plan),
            "full_context_tokens": store.full_context_tokens(),
        },
    }


def run_cloud_recall(families: list[str], *,
                     conversation_id: str | None = None,
                     max_searches: int = 8, store=None) -> dict:
    """Read-only: recall already-promoted lessons from Meko Cloud.

    One context_search per family, hard-capped at ``max_searches``
    families (free-tier quota does not renew). Pass an existing
    ``conversation_id`` to avoid even the conversation_create write.
    Output is redacted by construction: family names, queries, hit
    flags and call counts only — no datapack/conversation/memory
    ids. ``store`` is injectable for tests (mock; no Cloud call)."""
    unknown = [f for f in families if f not in FAMILIES]
    if unknown:
        raise ValueError(f"unknown families: {unknown}")
    if len(families) > max_searches:
        raise ValueError(
            f"{len(families)} families > --max-searches {max_searches}; "
            "raise the cap explicitly if you mean to spend the quota")
    if store is None:
        from .meko_store import MekoMemoryStore
        datapack_id = os.environ.get("MEKO_DATAPACK_ID")
        if not datapack_id:
            raise RuntimeError(
                "Set MEKO_DATAPACK_ID to your Meko datapack id")
        store = MekoMemoryStore(datapack_id=datapack_id,
                                conversation_id=conversation_id)
    out = {}
    for family in families:
        query = FAMILIES[family][1].search_query
        ctx = store.context_search(query)
        recalled = [m.tags[0] for m in ctx["memories"]]
        out[family] = {"query": query, "recalled_families": recalled,
                       "hit": family in recalled,
                       "source": ctx["source"],
                       "slice_tokens": ctx["slice_tokens"]}
    out["_call_counts"] = dict(store.call_counts)
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(
        description="Local pipeline (default) or read-only Cloud recall")
    ap.add_argument("--cloud-recall", nargs="+", metavar="FAMILY",
                    help="read-only knowledgebase_search recall check "
                         "for these families (needs MEKO_DATAPACK_ID; "
                         "spends one search per family)")
    ap.add_argument("--conversation-id",
                    help="existing Meko conversation id to reuse, so "
                         "no conversation_create write happens")
    ap.add_argument("--max-searches", type=int, default=8,
                    help="hard cap on families searched (default 8)")
    args = ap.parse_args()
    if args.cloud_recall:
        print(json.dumps(run_cloud_recall(
            args.cloud_recall,
            conversation_id=args.conversation_id,
            max_searches=args.max_searches), indent=2))
    else:
        report = run_local_pipeline()
        print(json.dumps(report, indent=2))
        print(format_stats(report["stats"]))
