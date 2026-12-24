---
marp: true
title: Upsolve Memory — ContextCon
description: A competitive-programming review coach where three agents share one Meko datapack.
paginate: true
---

# Upsolve Memory

**One agent's failure becomes every agent's advantage.**

A competitive-programming review coach where three agents share one
Meko datapack: Solver attempts, Reviewer promotes lessons, Coach
queues practice by weak tag.

ContextCon: Remember Everything · Built with AI assistance (Muse),
as the rules explicitly allow any model / MCP client.

<!-- Numbers on every slide match the 2026-12-22 20-family benchmark /
pipeline run. Re-run `python3 -m upsolve_memory.benchmark` and
`python3 -m upsolve_memory.pipeline` before exporting the final PDF;
if numbers moved, update this deck and DEMO_SCRIPT.md together. -->

---

# The problem: agents have amnesia

- Every fresh coding agent relearns the same edge cases the hard way.
- Competitive programmers already know the fix: **upsolve** — review
  every failure, tag the root cause, drill the same family.
- Upsolve Memory gives that routine to a team of agents, with Meko
  as the shared, persistent memory between them.

---

# Three agents, one datapack

| Agent | Job | Meko surface |
|---|---|---|
| Solver | Attempts problems, recalls before writing | `context_search`, artifacts |
| Reviewer | Turns failures into root-cause lessons | `memory_add` → `memory_promote` |
| Coach | Queues upsolve practice by weak tag | shared memory + KB checklists |

Plus: conversations with reasoning (decision traces),
knowledgebase checklists, versioned solution artifacts,
`track_token_usage`.

---

# The failure (live)

Fresh Solver, Merge Intervals, inclusive endpoints:

```text
[FAIL] Solver, first encounter: merge-intervals
       expected [[1, 3]], got [[1, 2], [2, 3]]
```

- `[1,2] + [2,3]` touch at an endpoint — inclusive intervals merge.
- Reviewer writes the root cause to private memory, then
  `memory_promote` lifts it to shared collective memory.

---

# The transfer (the money shot)

Brand-new Solver, different problem (Insert Interval):

```text
[FAIL] New Solver, memory off (amnesia baseline)
[PASS] New Solver, memory on (context_search)
```

- Memory off: repeats the exact mistake.
- Memory on: recalls the promoted lesson, passes first try.
- No session state carried over — the datapack is the memory.

---

# It generalizes: 20 mistake families

Interval endpoints · binary-search boundary · prefix-sum off-by-one ·
DP base case · knapsack item reuse · greedy sort-by-end · BFS
visited-on-enqueue · two-sum self-pairing · sliding-window shrink ·
Dijkstra stale entries · negative modulo wrap · float tolerance ·
monotonic stack · k-th index · anagram counts · grid boundary ·
DSU root finding · prefix-xor range · sort tie-break · floor division.

Each family: training problem (naive fails) + transfer problem +
root-cause lesson + KB checklist. Real code, real tests.

---

# Controlled experiment

Fresh datapack per family, so families cannot leak into each other:

| Metric | Result |
|---|---|
| Training pass rate (memory off) | 0% (0/20) |
| Transfer pass rate, memory off | **0% (0/20)** |
| Transfer pass rate, memory on | **100% (20/20)** |
| Recall precision | 100% |
| Retrieved slice | ~145 tokens |
| Full datapack prompt | ~1,718 tokens |
| Token saving | **91.6% (11.9x smaller slice)** |

Real-model check (honest): LFM3-1.7B seed 17/20 vs 17/20, hard
composite 4/8 off vs 5/8 on (one positive flip, n=8 — not a
claimed gain); Qwen3-30B hard set 15/16 off vs 14/16 on ungated, 15/16 with a
relevance gate (top-1, coverage/margin threshold, conditional
framing) — gate removes the net negative; no memory gain claimed; the
deterministic core isolates the memory mechanic. Gate under noise
(20 lessons + 60 distractors, gate_robustness_results.json): symptom
queries inject 20/20 correct, 0 wrong; raw statement queries (ungated
top-1 wrong 11/20) inject 5 correct, 1 wrong, abstain 14/20.
Private-knowledge check (pre-registered, PRIVATE_EVAL.md): 24 club
house conventions a model cannot guess, two runs of 12 — transfer
**3/24 memory-off → 19/24 memory-on+gate** (second run 1/12 → 10/12;
right lesson 23/24). Model-extracted lessons (Reviewer writes the
lesson from one failing test): only 3/12 — lesson quality is the
bottleneck, disclosed. Real CF WA case studies: CF_CASE_STUDY.md
(166A / 279B / 189A).

Local chars/4 token estimate; Cloud leg re-measures with
`track_token_usage`.

---

# Shared-datapack pipeline

One datapack, all 20 families, three agents:

- Transfer: **0/20 memory-off vs 20/20 memory-on**
- 20 shared lessons · 80 decision traces · 60 solution artifacts
- Coach plan: 21 items (20 weak tags + upsolve routine)
- Structured stats leg: per-family pass rates, mistake distribution
  (40 failed attempts, 0 with memory on), token savings

---

# A real Meko semantics finding

`memory_promote` moves a lesson **out of the private mem0 store into
the datapack knowledge base** — so promoted lessons are recalled with
`knowledgebase_search` (explicit `datapack_id`), not `memory_search`.

- Verified live on Meko Cloud (free tier, no card): conversations,
  decision traces, `memory_add`/`memory_promote`, KB document upload
  + indexing, `knowledgebase_search` recall, `artifact_put/get`,
  `track_token_usage`.
- All 20 family lessons promoted in Cloud (seed round 3,
  2026-12-22); 20-checklist KB document uploaded and indexed; recall
  verified 8/8 for the newest families via `knowledgebase_search`.
- Self-learning loop (local mirror of `selflearning_*`): 20/20 weak
  searches before the lesson, 20/20 closed after promote.
- Fallback: `memory_get_all(promoted=true)` preload.

---

# Why it wins the rubric

- **Meko use (30%)** — every context part: conversations, private→
  shared memory, KB, artifacts, decision traces, token tracking.
- **Impact (25%)** — upsolving is a daily routine for competitive
  programmers; shared memory means never solving it twice.
- **Technical (20%)** — controlled on/off experiment, deterministic
  core (no paid model), same interface local and Cloud, 42 tests.
- **Innovation (15%)** — failure-as-curriculum across agents, plus
  the promote→KB recall finding.
- **Presentation (10%)** — one story: fail → promote → pass.

---

# Try it

```bash
python3 demo.py                        # fail -> promote -> pass
python3 -m upsolve_memory.benchmark    # 20-family experiment
python3 -m upsolve_memory.pipeline     # 3-agent shared datapack
python3 build_demo_page.py             # static demo page
python3 -m unittest discover -s tests  # 42 tests, no key needed
```

Any model / MCP client can sit on top; the memory contract stays.

**Upsolve Memory — remember everything, repeat nothing.**
