#!/usr/bin/env python3
"""Upsolve Memory demo: one agent's failure becomes every agent's edge.

Story arc (the ContextCon pitch, runnable end to end):
1. Fresh Solver attempts Merge Intervals, fails the touching-endpoint test.
2. Reviewer extracts the root cause and promotes it to shared memory.
3. A brand-new Solver (no session state) attempts Insert Interval twice:
   without shared memory it repeats the mistake; with context_search it
   recalls the lesson and passes first try.
4. Coach turns the shared lesson into an upsolve plan.
5. Token contrast: full-datapack prompt vs the retrieved slice.
"""
from upsolve_memory.agents import Coach, Reviewer, Solver, seed_knowledge
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import INSERT, MERGE


def show(label: str, attempt: dict) -> None:
    verdict = "PASS" if attempt["passed"] else "FAIL"
    print(f"[{verdict}] {label}: {attempt['problem']}")
    for r in attempt["results"]:
        if not r["passed"]:
            print(f"       expected {r['expected']}, got {r['got']}")


def main() -> None:
    store = LocalMemoryStore()
    seed_knowledge(store)
    solver, reviewer, coach = Solver(store), Reviewer(store), Coach(store)

    first = solver.attempt(MERGE, use_memory=False)
    show("Solver, first encounter", first)

    reviewer.review_failure(MERGE, first)
    print("[MEMORY] Reviewer promoted lesson to shared memory:")
    print(f"       {store.memories[-1].text}")

    fresh = Solver(store).attempt(INSERT, use_memory=False)
    show("New Solver, memory off (amnesia baseline)", fresh)

    remembered = Solver(store).attempt(INSERT, use_memory=True)
    show("New Solver, memory on (context_search)", remembered)
    ctx = store.context_search("inclusive_endpoints interval endpoints merge")
    print(f"[TOKENS] full datapack ~{store.full_context_tokens()} tokens "
          f"vs retrieved slice ~{ctx['slice_tokens']} tokens")
    print(f"[TRACE] {len(store.decision_traces)} decision traces recorded; "
          f"artifacts: {sorted(store.artifacts)}")
    print("[COACH] Upsolve plan:")
    for line in coach.upsolve_plan():
        print(f"       - {line}")

    assert not first["passed"] and not fresh["passed"] and remembered["passed"]


if __name__ == "__main__":
    main()
