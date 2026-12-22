#!/usr/bin/env python3
"""Terminal素材 for the <5-minute submission video.

Run one segment at a time while screen-recording, or `--all` to
rehearse the full flow with timing cues printed between segments.
Everything is local and deterministic; numbers come from a fresh
benchmark/pipeline run so the screen always matches the deck.

Segments (target timings from DEMO_SCRIPT.md):
  hook      0:00-0:30  title card text
  failure   0:30-1:30  fresh Solver fails, Reviewer promotes
  transfer  1:30-2:30  amnesia FAIL vs memory-on PASS
  metrics   2:30-3:30  20-family benchmark table
  replay    3:30-4:00  self-learning replay: weak search -> lesson -> hit
  arch      4:00-4:30  datapack inventory + token contrast
  close     4:30-5:00  coach plan + closing line
"""
from __future__ import annotations

import argparse
import sys
import time

from upsolve_memory.agents import Coach, Reviewer, Solver, seed_knowledge
from upsolve_memory.benchmark import format_benchmark, run_benchmark
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.pipeline import run_local_pipeline
from upsolve_memory.problems import INSERT, MERGE


def _show(label, attempt):
    verdict = "PASS" if attempt["passed"] else "FAIL"
    print(f"[{verdict}] {label}: {attempt['problem']}")
    for r in attempt["results"]:
        if not r["passed"]:
            print(f"       expected {r['expected']}, got {r['got']}")


def _seeded_store():
    store = LocalMemoryStore()
    seed_knowledge(store)
    return store


def seg_hook():
    print("UPSOLVE MEMORY")
    print("One agent's failure becomes every agent's advantage.")
    print("Solver attempts. Reviewer promotes lessons. Coach queues practice.")
    print("Three agents, one Meko datapack.")


def seg_failure():
    store = _seeded_store()
    first = Solver(store).attempt(MERGE, use_memory=False)
    _show("Solver, first encounter", first)
    Reviewer(store).review_failure(MERGE, first)
    print("[MEMORY] Reviewer promoted lesson to shared memory:")
    print(f"       {store.memories[-1].text}")


def seg_transfer():
    store = _seeded_store()
    solver = Solver(store)
    Reviewer(store).review_failure(
        MERGE, solver.attempt(MERGE, use_memory=False))
    _show("New Solver, memory off (amnesia baseline)",
          Solver(store).attempt(INSERT, use_memory=False))
    _show("New Solver, memory on (context_search)",
          Solver(store).attempt(INSERT, use_memory=True))


def seg_metrics():
    print(format_benchmark(run_benchmark()))


def seg_replay():
    """Self-learning replay, local stand-in for Meko selflearning_*.

    A search issued before the lesson exists comes back weak; after
    Reviewer promotes the lesson, replaying the same query hits it.
    In Cloud this is selflearning_shortfalls -> add memory ->
    selflearning_verify; here the same arc runs on the local store.
    """
    store = _seeded_store()
    query = INSERT.search_query
    before = store.context_search(query)["memories"]
    print(f"[REPLAY] before lesson: query {query!r} -> "
          f"{len(before)} shared lesson(s)  (weak search)")
    solver = Solver(store)
    Reviewer(store).review_failure(
        MERGE, solver.attempt(MERGE, use_memory=False))
    after = store.context_search(query)["memories"]
    print(f"[REPLAY] after promote: same query -> "
          f"{len(after)} shared lesson(s)")
    for m in after:
        print(f"       [{m.tags[0]}] {m.text}")
    assert not before and after, "replay arc broken"


def seg_arch():
    report = run_local_pipeline()
    shared = report["shared_datapack"]
    bench = report["benchmark"]
    print(f"shared lessons={shared['shared_lessons']} "
          f"decision_traces={shared['decision_traces']} "
          f"artifacts={shared['artifacts']} "
          f"coach_items={shared['coach_plan_items']}")
    print(f"slice ~{bench['mean_slice_tokens']:.0f} tokens vs "
          f"full ~{bench['mean_full_context_tokens']:.0f} tokens "
          f"({100 * (1 - bench['mean_slice_tokens'] / bench['mean_full_context_tokens']):.1f}% saved)")
    print("Promoted lessons recall via knowledgebase_search "
          "(explicit datapack_id); memory_get_all(promoted=true) fallback.")


def seg_close():
    store = _seeded_store()
    solver = Solver(store)
    Reviewer(store).review_failure(
        MERGE, solver.attempt(MERGE, use_memory=False))
    print("[COACH] Upsolve plan:")
    for line in Coach(store).upsolve_plan():
        print(f"       - {line}")
    print("Never solve the same mistake twice. Built with AI assistance "
          "(Muse), as ContextCon explicitly allows.")


SEGMENTS = [("hook", "0:00-0:30", seg_hook),
            ("failure", "0:30-1:30", seg_failure),
            ("transfer", "1:30-2:30", seg_transfer),
            ("metrics", "2:30-3:30", seg_metrics),
            ("replay", "3:30-4:00", seg_replay),
            ("arch", "4:00-4:30", seg_arch),
            ("close", "4:30-5:00", seg_close)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("segment", nargs="?", default="all",
                        choices=["all"] + [s[0] for s in SEGMENTS])
    parser.add_argument("--pause", type=float, default=0.0,
                        help="seconds to pause between segments (rehearsal)")
    args = parser.parse_args()
    for name, timing, fn in SEGMENTS:
        if args.segment not in ("all", name):
            continue
        print(f"\n=== [{timing}] {name} ===")
        fn()
        if args.pause:
            time.sleep(args.pause)
    return 0


if __name__ == "__main__":
    sys.exit(main())
