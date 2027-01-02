# Upsolve Memory — ContextCon entry

A competitive-programming review coach where three agents share one
Meko datapack: **Solver** attempts problems, **Reviewer** turns failures
into promoted shared lessons, **Coach** queues upsolve practice by weak
tag. One agent's failure becomes every agent's advantage.

Built with AI assistance (Muse), as ContextCon explicitly allows any
model / MCP client. Registered on HackerEarth 2026-12-21; Meko Cloud
free account connected (default datapack `meko_default_datapack`, no
card bound, no paid resources).

Theme: **01 Coding agents and ADLC — One Memory, Every Coding
Agent** (also touches 02 Never Solve It Twice and 08 Token
efficiency, both measured below).

Live: repo https://github.com/114514xzx/upsolve-memory ·
demo https://114514xzx.github.io/upsolve-memory/demo.html ·
video `demo.mp4` in repo (3:12, subtitles `demo.srt`).

## Run (local, no key, no paid model)

Requires Python 3.10+. The core (demo, benchmark, pipeline, tests)
is standard library only; the artifact builders additionally need
matplotlib + Pillow (`build_presentation.py`, `build_demo_video.py`)
and ffmpeg (video/subtitles).

```bash
git clone https://github.com/114514xzx/upsolve-memory
cd upsolve-memory
python3 demo.py                        # fail -> promote -> pass story
python3 -m upsolve_memory.benchmark    # memory on/off experiment
python3 -m upsolve_memory.robustness   # recall under noise (below)
python3 -m upsolve_memory.pipeline     # full 3-agent shared-datapack run
python3 -m unittest discover -s tests -v   # 44 tests
python3 check_submission.py            # offline readiness check
```

Reproducing the Cloud / real-model legs needs your own accounts and
keys (none are in this repo): Meko Cloud via `MEKO_DATAPACK_ID`
(and optionally `MEKO_HELPER`, path to an MCP client helper;
`python3 -m upsolve_memory.pipeline --cloud-recall <family>...
--conversation-id <existing id> --max-searches 8` is the read-only
recall check), Nebius Token Factory via `NEBIUS_CHAT_HELPER`
(`run_private_eval*_nebius.py`, `run_hard_eval*.py`), OpenRouter via
`OPENROUTER_CHAT_HELPER` (`run_model_eval_openrouter.py`,
`run_hard_eval_openrouter.py`) or `MODEL_API_BASE` / `MODEL_API_KEY`
/ `MODEL_NAME` (`model_eval.py`). The `*_HELPER` variables point at
a small chat-helper script in our build environment; the defaults
are that environment's paths, so set them to your own client. The
recorded `*_results.json` files are the evidence for the numbers
below; re-running spends provider quota and, per the
pre-registrations, results are not re-rolled to chase a number.

## Results (measured 2026-12-21 to 2026-12-24)

20 mistake families / 40 seed problems (interval endpoints, binary-search
boundary, prefix-sum off-by-one, DP base case, knapsack item reuse,
greedy sort-by-end, BFS visited-on-enqueue, two-sum self-pairing,
sliding-window shrink, Dijkstra stale entries, negative modulo wrap,
float tolerance equality, monotonic-stack next-greater,
k-th index, anagram frequency counts, grid boundary neighbours,
DSU root finding, prefix-xor range, sort tie-break order,
floor division with negatives).
Each family: a training problem whose naive solution fails, a transfer
problem, a root-cause lesson, and a knowledgebase checklist
(`KB_CHECKLISTS.md`).

Controlled experiment (`benchmark.py`, fresh datapack per family):
training pass rate 0%, transfer pass rate **0% with memory off → 100%
with memory on**, recall precision 100%, retrieved slice ~145 estimated
tokens vs ~1,718 for the full datapack (local chars/4 estimate;
91.6% saved, 11.9x smaller slice).
Shared-datapack pipeline: transfer 0/20 memory-off vs 20/20 memory-on,
20 shared lessons, 80 decision traces, 60 artifacts, 21-item Coach
plan, a structured-stats leg (`upsolve_memory/stats.py`:
per-family pass rates, mistake distribution, token savings), and a
self-learning loop (`upsolve_memory/selflearning.py`, local mirror of
Meko `selflearning_*`): 20/20 weak searches before the lesson exists,
20/20 closed after promote, verify hit rate 100%.

Recall robustness (`robustness.py`, the anti-circularity check): the
headline benchmark isolates families in fresh datapacks, so we also
run ONE shared datapack with all 20 lessons plus 60 distractor notes.
Symptom-phrased queries (what a Solver asks after a failed test) rank
the right lesson **top-1 in 20/20** despite the noise. Raw
title+statement queries are the honest weak spot of local keyword
ranking (top-1 45%, top-3 65%) — which is why the production design
recalls through Meko's server-side hybrid search instead. Cloud
recall itself was only spot-checked per seed round (15 lessons
recall-verified across rounds 3+4+8, latest 8/8; see
`cloud_evidence.json`), not benchmarked as a ranking system.

### Limitations, stated plainly

- The deterministic Solver picks between a naive and a guarded
  variant; it proves the memory contract (recall → different code →
  pass), not model coding ability. `ModelBackedSolver` swaps in any
  model behind the same contract, but no paid model was run for the
  headline numbers.
- Problems are self-written seed problems modelled on classic
  Codeforces-style pitfalls, not scraped CF statements; 20 families
  is prototype scale. All 20 families are mapped to real CF problems
  where the same pitfall decides AC/WA (`CF_MAPPING.md`, three worked end to end in `CF_CASE_STUDY.md`; first 11 ids
  verified against the official CF API 2026-12-22, remaining 9 added
  2026-12-23 via problemset mirrors/editorials; the float-tolerance
  row is a closest-match with an explicit caveat).
- Real-model runs (2026-12-22/23, OpenRouter free tier, $0,
  `model_eval_results.json`): Nemotron 3 Ultra solved 5/5 transfer
  problems with memory off and 5/5 on — a frontier model leaves no
  headroom at seed scale. LFM3-1.7B full 20-family run
  (2026-12-23, after a 7/8 vs 6/8 partial run hit the free daily cap
  on 2026-12-22): **17/20 memory off vs 17/20 memory on — no measured
  memory gain at seed scale**. The seed transfer problems are too
  easy for either model to leave headroom (the lesson flipped
  `dp_base_case` fail→pass and `dsu_root_finding` pass→fail, net
  zero; `bfs_visited_on_enqueue` and `dijkstra_visited_on_push`
  failed both ways). Impact therefore rests on the CF-mapped pitfall
  line above, not on a real-model delta; headline numbers do not
  depend on either run.
- Hard composite transfer set (2026-12-23/24, `HARD_EVAL.md`
  pre-registered protocol, `hard_eval_results.json`): 8 problems
  embedding one family's pitfall in a multi-step disguised task,
  run in the fixed family order across two days of free quota
  (first 4 families 2026-12-23, remaining 4 on 2026-12-24 after
  the quota reset; no re-runs). LFM3-1.7B complete result:
  **4/8 memory off vs 5/8 memory on**. The only flip was positive
  (`binary_search_boundary` fail→pass with the recalled lesson);
  BFS-grid, Dijkstra-coupon and knapsack-limited-picks failed
  both ways despite the lesson, and the other four passed both
  ways. One flip in n=8, single run: suggestive at most, not a
  claimed memory gain.
- Large-model hard run (2026-12-23, Nebius Token Factory,
  `hard_eval_nebius_results.json`): set expanded to **16 hard
  problems**, Qwen3-30B-A3B-Instruct memory **off 15/16 vs on
  14/16** (est. cost $0.002). A 30B model already avoids nearly
  every pitfall unaided, so there is still no headroom to measure a
  memory gain; the one flip was negative (sort tiebreak). Honest
  conclusion across 1.7B/30B/frontier: pitfall lessons help agents
  that do not already know them, which our deterministic benchmark
  models; the one positive flip at 1.7B hard scale is not by itself
  a measured real-model gain.
- Relevance-gate follow-up (2026-12-23, pre-registered in
  `HARD_EVAL.md`, `hard_eval_gate_results.json`): ungated injection
  flipped one problem pass->fail, so recall now passes a relevance
  gate — at most top-1 lesson, IDF-weighted symptom coverage
  >=0.30 and >=1.25x runner-up, else inject nothing — and the
  prompt frames the lesson conditionally (statement wins).
  Qwen3-30B same 16 hard problems, memory on+gate: **15/16**
  (vs off 15/16, ungated on 14/16; est. cost $0.001). The gate
  removed the net negative (Dijkstra-coupon now passes; sort
  tiebreak still fails with the lesson). Single run, provider
  nondeterminism possible: we claim "no longer net-negative",
  not a memory gain. The threshold itself is exercised locally in
  one shared noisy datapack (20 lessons + 60 distractors,
  `gate_robustness_results.json`, deterministic, no model calls):
  symptom queries inject correctly **20/20, 0 wrong**; raw
  statement queries — where ungated top-1 is wrong 11/20 — inject
  5 correct, **1 wrong, and abstain 14/20**, converting most
  would-be distractions into unaided solving (at the cost of also
  abstaining on some correct recalls); 5/5 irrelevant queries
  abstain. 44 tests green.
- Private-convention cross-session runs (2026-12-23/24, pre-registered
  in `PRIVATE_EVAL.md`, `private_eval_results.json` +
  `private_eval_v2_results.json`): textbook pitfalls are in model
  weights, so we tested knowledge that is not — 24 arbitrary "club
  house conventions" (end-exclusive bookings, name-desc tiebreak,
  1-based seat wrap, ordered pairs, diagonal adjacency, round-half-down,
  upper median, ceiling division, dense ranking, queue-serves-newest,
  vowels-include-y, leap=divisible-by-4, Chebyshev distance, multiset
  intersection, self-loop degree 1, 1-is-prime, and more). Two runs of
  12, Qwen3-30B, session A train (convention unstated, no example)
  2/12 then 0/12; stateless session B transfer **2/12 → 9/12** then
  **1/12 → 10/12** memory-off → memory-on+gate; **combined 3/24
  memory off → 19/24 memory on+gate**, right lesson recalled 23/24
  (one gate abstention). Lessons templated (editorial-style),
  conventions fictional, single run each — disclosed.
- Model-extracted lessons (2026-12-24, same pre-registration): to
  answer the "templated lesson" caveat, the Reviewer model wrote each
  of the 12 new lessons itself from the training statement, the
  Solver's actual code and the first failing test — no hand-editing,
  texts recorded verbatim. Transfer with extracted lessons:
  **3/12** (vs 10/12 templated, 1/12 off; gate recalled the extracted
  lesson 8/12). Manual audit: only ~4/12 extracted lessons state the
  convention correctly — one failing test underdetermines an arbitrary
  rule, and the model often restates the default convention. Honest
  conclusion: recall+application works when the lesson is right;
  lesson *quality* is the bottleneck, which is why the pipeline
  verifies promoted lessons (self-learning loop) instead of trusting
  a single extraction.
- Extraction-fix attempt v3 (2026-12-24, pre-registered in
  `PRIVATE_EVAL.md` before the run, `private_eval_v3_results.json`):
  we tried to relieve the extraction bottleneck with (1) all train
  verdicts instead of the first failing test, (2) an explicit
  default-vs-club contrast in the lesson, and (3) a pre-promote
  verification loop (Solver redoes the train problem with the lesson;
  Reviewer revises on failure, at most 2 revisions). It did **not**
  work: transfer **1/12** with v3 extracted lessons, worse than v2
  extracted 3/12 (templated reference 10/12, memory-off 1/12);
  train verification passed only 5/12 despite 15 revisions total,
  and the gate recalled the right family 7/12 (78 calls, est.
  $0.0028). Mechanism, from the recorded lesson texts: the contrast
  prompt seems to anchor the Reviewer on the default convention
  (several final lessons restate the default rule, e.g. leap-year
  and prime); temperature-0 revisions mostly repeat the same wrong
  hypothesis instead of exploring; and passing train verification
  does not mean the lesson is right — 4 of the 5 verification passes
  still failed transfer (gate abstention/wrong recall or a lesson
  too imprecise to generalize). Negative result, reported as-is:
  single-model self-extraction + self-verification did not relieve
  the bottleneck; templated/editorial lessons remain the measured
  path, and lesson quality is still the open problem.
- Real CF case studies (`CF_CASE_STUDY.md`,
  `upsolve_memory/cf_case_study.py`): three mapped problems worked
  end to end — 166A Rank List (sort tie-break), 279B Books (window
  shrink, not reset), 189A Cut Ribbon (unreachable DP states stay
  -inf) — each with a runnable naive WA, concrete counterexample,
  promoted lesson and guarded fix, covered by tests.
- Token counts are a local chars/4 estimate, not provider billing.
- Structured stats live locally because Meko exposes no raw
  SQL/Postgres MCP tool (checked via list-tools); `project_stats`
  and `selflearning_*` are the server-side counterparts.

## Meko Cloud status (spot-checked live 2026-12-21/22)

Exercised live against the free datapack: `conversation_create`,
`conversation_add_message` with reasoning traces, `memory_add`,
`memory_promote`, `artifact_put/get`, `knowledgebase_search` recall,
and one `track_token_usage` call in the smoke run recording a local
chars/4 estimate (input_tokens=115) — that records usage; it is not
provider billing and did not re-measure the benchmark token saving,
which remains a local estimate. Redacted evidence (dates, call
counts, recall hits; no datapack/conversation/memory ids) is in
`cloud_evidence.json`; the raw reports stay gitignored locally.

Key finding: `memory_promote` moves a lesson out of the private mem0
store into the datapack knowledge base, so promoted lessons are recalled
with **`knowledgebase_search`** (explicit `datapack_id`), not
`memory_search`. All 20 family lessons are added and promoted in
Cloud (seed round 3 completed 2026-12-22: 8 newest lessons
added+promoted, recall verified 8/8 via `knowledgebase_search`), and
the 20-checklist `KB_CHECKLISTS.md` is uploaded and indexed;
`memory_get_all(promoted=true)` is the deterministic fallback.
Recall was verified per seed round for the lessons added in that
round — 3/3 + 4/4 + 8/8 = 15 lessons individually recall-checked,
latest round 8/8 — not all 20 in one sweep.

`cloud_seed.py` did those seeds (presigned-S3 KB upload + status
polling, lesson add/promote, recall verification within a hard cap of
10 searches), each round adding only the newest lessons and never
rewriting ones already in Cloud.
Structured-stats check (2026-12-21, list-tools only): Meko exposes no
raw SQL/Postgres tool; the candidates are `project_stats` (project
totals) and the `selflearning_*` family (search quality), neither
allowlisted yet, so attempt statistics live in `stats.py` locally.

```bash
python3 cloud_seed.py                  # guard: refuses re-run
python3 cloud_seed.py --force --execute  # re-seed (guarded; all 20 already in Cloud)
```

## How it maps to Meko

`upsolve_memory/memory_store.py` is a local stand-in whose interface
mirrors the Meko MCP tools; `upsolve_memory/meko_store.py` is the real
Cloud backend with the same interface, so agent logic does not change
between local and Cloud runs. Every Cloud call is counted
(`call_counts`); nothing retries silently, because the free-tier datapack count is a
cumulative cap (monthly conversation/retrieval quotas do renew, the
datapack cap does not).

| Prototype | Meko |
|---|---|
| `conversation_create/add_message` (+ reasoning) | conversations + decision traces |
| `memory_add` → `memory_promote` | private memory → shared collective memory (KB) |
| `knowledgebase_upload_document/search` | knowledgebase checklists + promoted-lesson recall |
| `artifact_put/get` | versioned artifacts (solutions) |
| `context_search` | unified slice (KB search first, promoted preload fallback) |
| slice vs full-context tokens | token-efficiency baseline vs Meko |

## Layout

- `demo.py` — end-to-end story, asserts the fail → learn → pass arc
- `upsolve_memory/agents.py` — Solver / Reviewer / Coach (deterministic;
  a model-backed solver can replace code choice)
- `upsolve_memory/problems.py` — 20 families, real code + real tests,
  lessons, KB checklists
- `upsolve_memory/memory_store.py` — local datapack stand-in
- `upsolve_memory/meko_store.py` — Meko Cloud backend (same interface)
- `upsolve_memory/benchmark.py` — memory on/off controlled experiment
- `upsolve_memory/pipeline.py` — 3-agent shared-datapack pipeline +
  read-only Cloud recall check
- `upsolve_memory/stats.py` — structured attempt statistics
- `upsolve_memory/selflearning.py` — shortfall → promote → verify loop
- `upsolve_memory/hard_problems.py` — 16 composite hard transfer
  problems (pitfall embedded in a multi-step task) + `HARD_EVAL.md`
  pre-registered real-model protocol
- `upsolve_memory/private_problems.py` — 24 private-convention
  families + `PRIVATE_EVAL.md` pre-registered protocol (templated,
  model-extracted v2, and the negative extraction-fix v3)
- `upsolve_memory/cf_case_study.py` + `CF_CASE_STUDY.md` /
  `CF_MAPPING.md` — real Codeforces WA case studies and the
  20-family CF problem mapping
- `run_*_eval_*.py` + `*_results.json` — real-model eval runners
  (Nebius/OpenRouter) and their recorded results, incl.
  `private_eval_v3_results.json`, `hard_eval_gate_results.json`,
  `gate_robustness_results.json`, `model_eval_results.json`
- `cloud_evidence.json` — redacted Meko Cloud evidence (call counts,
  per-round recall verification; raw reports gitignored)
- `check_narration.py` — narration timing validator (<5:00)
- `check_submission.py` — offline readiness check (numbers vs fresh
  benchmark, no secrets/stale claims, artifacts present)
- `cloud_seed.py` — Cloud seed (KB upload + lessons + recall; 20/20 done)
- `record_demo.py` — timed terminal segments for the submission video
- `KB_CHECKLISTS.md` — uploadable knowledgebase document (20 checklists)
- `PRESENTATION.pdf` — submission deck (11 slides), built by
  `build_presentation.py`; `PRESENTATION.md` is a content mirror of
  the deck text (not a Marp export source — direct Marp export
  overflows; rebuild the PDF with the builder)
- `build_demo_page.py` / `demo.html` — static Demo Link page
- `DEMO_SCRIPT.md` — <5-minute submission video outline
- `SUBMISSION.md` — submission checklist and status
- `SUBMISSION_FORM.md` — ready-to-paste HackerEarth form draft
- `tests/` — 44 unit tests
