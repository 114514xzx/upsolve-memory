"""Controlled memory on/off experiment across all problem families.

Protocol per family (fresh datapack each time, so families cannot leak
into each other):
1. Solver attempts the training problem with memory off -> fails.
2. Reviewer promotes the root-cause lesson to shared memory.
3. A brand-new Solver attempts the transfer problem memory-off
   (amnesia baseline) and memory-on (context_search recall).
Metrics: pass rates, retrieved-slice tokens vs full-datapack tokens,
and whether the recalled lesson is the right family (precision).
Deterministic and local: no Meko key, no paid model.  These are
prototype-scale numbers for the demo story, not a leaderboard claim;
the Cloud datapack run will re-measure with track_token_usage.
"""
from __future__ import annotations

from .agents import Reviewer, Solver, seed_knowledge
from .memory_store import LocalMemoryStore
from .problems import FAMILIES


def run_family(family: str) -> dict:
    train, transfer = FAMILIES[family]
    store = LocalMemoryStore()
    seed_knowledge(store)
    first = Solver(store).attempt(train, use_memory=False)
    Reviewer(store).review_failure(train, first)
    off = Solver(store).attempt(transfer, use_memory=False)
    on = Solver(store).attempt(transfer, use_memory=True)
    ctx = store.context_search(transfer.search_query)
    recalled_families = [m.tags[0] for m in ctx["memories"]]
    return {
        "family": family,
        "train_passed": first["passed"],
        "transfer_memory_off_passed": off["passed"],
        "transfer_memory_on_passed": on["passed"],
        "recalled_families": recalled_families,
        "recall_precision": (
            recalled_families.count(family) / len(recalled_families)
            if recalled_families else 0.0),
        "slice_tokens": ctx["slice_tokens"],
        "full_context_tokens": store.full_context_tokens(),
        "decision_traces": len(store.decision_traces),
    }


def run_benchmark() -> dict:
    rows = [run_family(f) for f in FAMILIES]
    n = len(rows)
    return {
        "families": n,
        "train_pass_rate": sum(r["train_passed"] for r in rows) / n,
        "transfer_memory_off_pass_rate":
            sum(r["transfer_memory_off_passed"] for r in rows) / n,
        "transfer_memory_on_pass_rate":
            sum(r["transfer_memory_on_passed"] for r in rows) / n,
        "mean_recall_precision":
            sum(r["recall_precision"] for r in rows) / n,
        "mean_slice_tokens": sum(r["slice_tokens"] for r in rows) / n,
        "mean_full_context_tokens":
            sum(r["full_context_tokens"] for r in rows) / n,
        "rows": rows,
    }


def format_benchmark(result: dict) -> str:
    lines = [
        f"families={result['families']} "
        f"train_pass={result['train_pass_rate']:.0%} "
        f"transfer_off={result['transfer_memory_off_pass_rate']:.0%} "
        f"transfer_on={result['transfer_memory_on_pass_rate']:.0%} "
        f"recall_precision={result['mean_recall_precision']:.0%} "
        f"slice~{result['mean_slice_tokens']:.0f}tok "
        f"full~{result['mean_full_context_tokens']:.0f}tok",
    ]
    for r in result["rows"]:
        lines.append(
            f"  {r['family']}: off={'PASS' if r['transfer_memory_off_passed'] else 'FAIL'} "
            f"on={'PASS' if r['transfer_memory_on_passed'] else 'FAIL'} "
            f"slice~{r['slice_tokens']}tok full~{r['full_context_tokens']}tok")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_benchmark(run_benchmark()))
