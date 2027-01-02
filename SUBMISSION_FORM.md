# HackerEarth submission form — ready-to-paste draft

Prepared 2026-12-22, updated 2027-01-01, **not submitted**. Repo/demo/video are live;
final submit needs the
user's confirmation (internal target: evening of 2027-01-16 Beijing).
Run `python3 check_submission.py` before pasting — it verifies these
numbers still match a fresh benchmark run.

## Project title

Upsolve Memory — one agent's failure becomes every agent's advantage

Short-title fallback (if the field caps at 50/60 chars): **Upsolve
Memory** — the tagline below carries the rest.

## Tagline (short description)

A competitive-programming review coach where Solver, Reviewer and
Coach agents share one Meko datapack: failures become promoted shared
lessons, so the team never solves the same mistake twice.

Short tagline fallback (120 chars, if the field caps at 140/160):
Three agents share one Meko datapack: failures become promoted lessons, so the team never solves the same mistake twice.

## Description (long)

Competitive programmers have a routine for not repeating mistakes:
upsolve — review every failure, tag the root cause, drill the same
family. Coding agents have no such routine; every fresh session
relearns the same edge cases the hard way. Upsolve Memory gives that
routine to a team of three agents sharing one Meko datapack.

- **Solver** attempts a problem and records its decision trace in a
  conversation.
- **Reviewer** turns each failure into a root-cause lesson in private
  memory, then `memory_promote` lifts it into shared collective
  memory.
- **Coach** reads the weak tags and queues upsolve practice.

The seed set covers 20 mistake families / 40 problems (interval
endpoints, binary-search boundary, prefix-sum off-by-one, DP base
case, knapsack item reuse, greedy sort-by-end, BFS visited timing,
two-sum self-pairing, sliding-window shrink, Dijkstra stale entries,
negative modulo, float tolerance, monotonic stack, k-th index,
anagram counts, grid boundaries, DSU root finding, prefix-xor range,
sort tie-breaks, floor division with negatives), each with a training
problem whose naive solution fails, a transfer problem, a root-cause
lesson and a knowledgebase checklist.

Controlled experiment (fresh datapack per family): training pass 0%,
transfer 0/20 with memory off → 20/20 with memory on, recall
precision 100%, retrieved slice ~145 estimated tokens vs ~1,718 for
the full datapack (91.6% saved). The shared-datapack pipeline keeps
20 shared lessons, 80 decision traces, 60 artifacts and a 21-item
Coach plan, plus structured attempt statistics and a self-learning
loop (20/20 weak searches before the lesson exists, 20/20 closed
after promote, verify hit rate 100%).

All 20 lessons are added and promoted live on Meko Cloud's free
tier (recall verified per seed round for 15 of them — 3+4+8, latest
round 8/8; redacted evidence in `cloud_evidence.json`), and the
20-checklist knowledgebase document is uploaded and indexed. A real platform finding shaped the design:
`memory_promote` moves a lesson out of the private mem0 store into
the datapack knowledge base, so promoted lessons are recalled with
`knowledgebase_search` (explicit `datapack_id`), not `memory_search`.

Real-model checks are reported honestly in the README: LFM3-1.7B
seed transfer 17/20 memory-off vs 17/20 memory-on. On an 8-problem hard composite set (pre-registered, HARD_EVAL.md) the same 1.7B model scored 4/8 memory-off vs 5/8 memory-on — a single positive flip at n=8, reported for completeness, not claimed as a measured gain; and Qwen3-30B
on a 16-problem hard composite set 15/16 off vs 14/16 on ungated;
a relevance gate (top-1 only, symptom-coverage/margin threshold,
conditional framing) brought memory-on to 15/16 — no longer
net-negative, still no claimed gain. Gate under noise (20 lessons +
60 distractors): symptom queries inject 20/20 correct, 0 wrong; raw
statement queries inject 5 correct, 1 wrong, abstain 14/20. Strong
models already avoid most of these pitfalls unaided, so we claim no
textbook-pitfall delta at this scale. Where memory does measurably
pay is private knowledge: in pre-registered cross-session runs
(`PRIVATE_EVAL.md`) with 24 arbitrary club house conventions a model
cannot guess (two runs of 12), Qwen3-30B scored **3/24 memory-off →
19/24 memory-on** with the relevance gate (second run 1/12 → 10/12;
right lesson recalled 23/24 from a store also holding the 20
textbook lessons; lessons templated, conventions fictional, single
run each — all disclosed in README). We also tested model-extracted
lessons — the Reviewer model writing each lesson from one failing
test, no hand-editing: only 3/12 transfer, because one verdict
underdetermines an arbitrary rule; lesson quality, not recall, is
the bottleneck. We then pre-registered an extraction-fix attempt
(v3: all train verdicts, explicit default-vs-club contrast, and a
pre-promote verification loop with up to 2 revisions) — it did not
relieve the bottleneck: transfer 1/12, worse than v2's 3/12
(verification passed 5/12, gate recalled the right family 7/12,
78 calls, est. $0.0028). The contrast prompt seems to anchor the
Reviewer on the default convention, temperature-0 revisions repeat
the same wrong hypothesis, and passing train verification does not
mean the lesson is right. We report that negative result rather
than hiding it; templated/editorial lessons remain the measured
path and lesson quality is the open problem. Three mapped Codeforces problems are worked
end to end as WA case studies in `CF_CASE_STUDY.md` (166A Rank List,
279B Books, 189A Cut Ribbon).
The controlled deterministic
experiment isolates what the shared-memory mechanic itself buys,
and all 20 families map to real Codeforces problems
(`CF_MAPPING.md`).

The deterministic core runs locally with no key and no paid model
(`python3 demo.py`); the same agent interface runs against the local
store or the real Meko Cloud backend, and a model-backed Solver can
replace code choice. Built with AI assistance (Muse), as ContextCon
explicitly allows any model / MCP client.

## Description (short fallback, ~1,100 chars)

Use only if the form field has a length cap the long version exceeds.

Upsolve Memory is a competitive-programming review coach where three
agents share one Meko datapack: Solver attempts problems and records
decision traces, Reviewer turns each failure into a root-cause lesson
and lifts it from private memory into shared collective memory with
memory_promote, and Coach queues upsolve practice by weak tag. One
agent's failure becomes every agent's advantage.

The seed set covers 20 mistake families / 40 problems (interval
endpoints, binary-search boundary, knapsack item reuse, BFS visited
timing, Dijkstra stale entries, DSU root finding, floor division with
negatives, and 13 more), each mapped to a real Codeforces problem.
Controlled experiment: transfer 0/20 with memory off → 20/20 with
memory on, recall precision 100%, retrieved slice ~145 estimated
tokens vs ~1,718 for the full datapack (91.6% saved). All 20 lessons
are promoted live on Meko Cloud's free tier (15 recall-verified across
seed rounds 3+4+8); promoted lessons are recalled via
knowledgebase_search, a platform behaviour we found and designed
around.

Honest real-model results: textbook pitfalls leave no headroom
(LFM3-1.7B 17/20 memory-off vs 17/20 on), but private knowledge does —
with 24 arbitrary club house conventions a model cannot guess,
Qwen3-30B scored 3/24 memory-off → 19/24 memory-on with a relevance
gate. Model-extracted lessons remain the bottleneck (3/12 transfer;
a pre-registered extraction-fix attempt scored 1/12 — reported, not
hidden). 44 tests, deterministic core runs locally with no key.
Built with AI assistance (Muse), as ContextCon allows.

## Challenges we ran into

- Promoted lessons vanished from memory_search: memory_promote moves
  a lesson out of the private mem0 store into the datapack knowledge
  base, so recall must go through knowledgebase_search with an
  explicit datapack_id. We found this by live probing and designed
  around it (preload fallback included).
- Textbook pitfalls leave no measurable headroom for strong models
  (LFM3-1.7B 17/20 vs 17/20; Qwen3-30B hard set 15/16 off vs 14/16
  ungated on). We added a relevance gate (back to 15/16, no gain
  claimed) and measured where memory does pay: private conventions
  a model cannot guess (3/24 → 19/24 on+gate).
- Lesson quality is the bottleneck: model-extracted lessons transfer
  only 3/12, and a pre-registered extraction-fix attempt scored
  1/12. Both negative results are reported, not hidden.

## What's next

- Better lesson extraction (contrastive verdicts, human-in-the-loop
  review before promote) — the measured bottleneck.
- Larger, real upsolve sets from Codeforces submissions instead of
  seed families (all 20 families already map to real CF problems).
- Live self-learning status checks against Meko Cloud
  (project_stats / selflearning_*), currently local-mirrored.

## How Meko / shared memory is used

Conversations with reasoning traces (decision history), private
memory → `memory_promote` → shared collective memory (the core
mechanic), knowledgebase checklists + promoted-lesson recall via
`knowledgebase_search`, and versioned artifacts for solutions, all
exercised live on the free tier. Structured attempt statistics are
computed locally (`stats.py`) because Meko exposes no raw
SQL/Postgres tool; token figures are a local chars/4 estimate
(`track_token_usage` was called once in the Cloud smoke run to
record such an estimate, not provider billing). The memory on/off
experiment helps isolate what shared memory itself buys in this
deterministic setting: 0/20 → 20/20 (real-model deltas, including
where they are zero or negative, are reported above and in the
README).

## Tech stack / tags

Python (core stdlib only; artifact builders use matplotlib/Pillow/ffmpeg), Meko MCP (Meko Cloud free tier), multi-agent,
shared memory, competitive programming, MCP client. Any model can sit
on top; no paid model is required to run the demo.

## Theme / track

Primary: **01 Coding agents and ADLC — One Memory, Every Coding
Agent**. Secondary (if multi-select): 02 Never Solve It Twice,
08 Token efficiency.

## Links

- Public repo: https://github.com/114514xzx/upsolve-memory
- Demo Link: https://114514xzx.github.io/upsolve-memory/demo.html
- Demo video (<5:00): https://github.com/114514xzx/upsolve-memory/blob/main/demo.mp4 (3:12, animated; subtitles https://github.com/114514xzx/upsolve-memory/blob/main/demo.srt)
  - Raw direct-link fallback (paste one or the other, not both): https://raw.githubusercontent.com/114514xzx/upsolve-memory/main/demo.mp4
- Presentation: https://github.com/114514xzx/upsolve-memory/blob/main/PRESENTATION.pdf (11 slides)

## Setup (for judges)

```bash
python3 demo.py                        # fail -> promote -> pass story
python3 -m upsolve_memory.benchmark    # memory on/off experiment
python3 -m upsolve_memory.pipeline     # full 3-agent shared-datapack run
python3 -m unittest discover -s tests -v   # 44 tests
python3 check_submission.py            # offline readiness check
```

No API key, card, or paid model needed for the local run.
