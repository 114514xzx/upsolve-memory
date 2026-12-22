"""Self-learning shortfall -> promote -> verify experiment (local).

Mirrors the Meko self-learning loop (selflearning_query_log /
selflearning_shortfalls / selflearning_verify) on the local store so
the arc is measurable without Cloud quota:

Per family, fresh datapack:
1. Solver searches for the transfer problem's lesson BEFORE it exists
   -> weak search (shortfall logged).
2. Solver fails the training problem; Reviewer promotes the lesson.
3. The identical query is replayed -> must hit exactly that family's
   lesson (verify).

Aggregate: shortfalls detected, shortfalls closed after promote,
verify hit rate. Deterministic, no key, no paid model.
"""
from __future__ import annotations

from .agents import Reviewer, Solver, seed_knowledge
from .memory_store import LocalMemoryStore
from .problems import FAMILIES


def run_family(family: str) -> dict:
    train, transfer = FAMILIES[family]
    store = LocalMemoryStore()
    seed_knowledge(store)
    query = transfer.search_query
    before = store.context_search(query)["memories"]
    shortfall = not any(family in m.tags for m in before)
    first = Solver(store).attempt(train, use_memory=False)
    Reviewer(store).review_failure(train, first)
    after = store.context_search(query)["memories"]
    hit_families = [m.tags[0] for m in after]
    verified = family in hit_families
    return {
        "family": family,
        "query": query,
        "hits_before": len(before),
        "shortfall_detected": shortfall,
        "hits_after": len(after),
        "verified": verified,
        "verify_precision": (hit_families.count(family) / len(hit_families)
                             if hit_families else 0.0),
    }


def run_selflearning() -> dict:
    rows = [run_family(f) for f in FAMILIES]
    n = len(rows)
    return {
        "families": n,
        "shortfalls_detected": sum(r["shortfall_detected"] for r in rows),
        "shortfalls_closed": sum(
            1 for r in rows if r["shortfall_detected"] and r["verified"]),
        "verify_hit_rate": sum(r["verified"] for r in rows) / n,
        "mean_verify_precision":
            sum(r["verify_precision"] for r in rows) / n,
        "rows": rows,
    }


def format_selflearning(result: dict) -> str:
    n = result["families"]
    lines = [
        f"self-learning loop: {result['shortfalls_detected']}/{n} weak "
        f"searches (shortfalls) before lesson, "
        f"{result['shortfalls_closed']}/{n} closed after promote, "
        f"verify hit rate {result['verify_hit_rate']:.0%}, "
        f"verify precision {result['mean_verify_precision']:.0%}"]
    for r in result["rows"]:
        lines.append(
            f"  {r['family']}: before={r['hits_before']} hit(s) "
            f"after={r['hits_after']} hit(s) "
            f"{'VERIFIED' if r['verified'] else 'MISS'}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_selflearning(run_selflearning()))
