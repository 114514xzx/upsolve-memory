# Hard transfer evaluation (pre-registered 2026-12-23)

Why: seed transfer problems gave no measurable memory delta with a
real model (Nemotron 3 Ultra 5/5 vs 5/5; LFM3-1.7B 17/20 vs 17/20 —
see README / model_eval_results.json). The 8 composite problems in
`upsolve_memory/hard_problems.py` embed one family's pitfall inside a
multi-step disguised task; the recalled lesson is necessary but not
sufficient, and statements do not hint at the pitfall.

Protocol (fixed before any hard run):

- Model: `liquid/lfm-3-1.7b:free` via OpenRouter free tier
  (50 requests/day; no card, no paid calls).
- Same prompt builder as the seed eval; memory off = no lesson,
  memory on = recalled shared lesson for that family.
- Family order is fixed: bfs_visited_on_enqueue,
  dijkstra_visited_on_push, dp_base_case, dsu_root_finding,
  knapsack_item_reuse, sliding_window_shrink,
  binary_search_boundary, inclusive_endpoints.
- 2026-12-23 quota: 40/50 already spent on the seed run, so only the
  first 4 families (8 requests) run today; the remaining 4 run after
  the next quota reset. All rows are reported, including flips where
  memory hurts. No re-runs to chase a better number; temperature 0.
- Deterministic sanity: guarded code passes all 5 tests per problem,
  pitfall-only naive code fails (tests/test_hard_problems.py).

Results land in `hard_eval_results.json` via
`run_hard_eval_openrouter.py`.

Completion (2026-12-24): remaining 4 families
(knapsack_item_reuse, sliding_window_shrink,
binary_search_boundary, inclusive_endpoints) ran after the quota
reset, 8 requests, no re-runs. Final LFM3-1.7B: memory off 4/8,
memory on 5/8; only flip binary_search_boundary fail->pass;
knapsack failed both ways. (Two upstream 429 rate-limit responses
were retried by the harness before a result was returned; no
completed family was re-run.)

## Nebius large-model run (pre-registered 2026-12-23, before run)
- Expanded to 16 hard problems (8 new families).
- Model Qwen/Qwen3-30B-A3B-Instruct-2507 via Nebius Token Factory
  ($0.10/$0.30 per 1M; DeepSeek-V4.1-Flash-1017 returned 529 overloaded
  on probe). Temperature 0, memory off/on all 16, budget <$5,
  all rows reported, no re-runs.
- Amendment before second run: DeepSeek-V4-Pro-0813 same 16 off/on,
  max_tokens 4000 (reasoning), est <$1. Qwen result already recorded.

## Relevance-gate run (pre-registered 2026-12-23, before run)
- Motivation: Qwen3-30B memory on flipped sort_tiebreak pass->fail
  (off 15/16, on 14/16): ungated lesson injection can distract.
- Change: `relevance_gate` injects at most top-1 lesson, only if
  IDF-weighted symptom coverage >=0.30 and >=1.25x runner-up;
  prompt frames lesson conditionally (statement wins on conflict).
- Run: same Qwen3-30B, same 16 hard problems, memory on+gate only
  (16 calls, temp 0, budget <$2), compared against recorded
  off 15/16 and ungated on 14/16. All rows + gate decisions
  reported; no re-runs. Note: per-family store holds one lesson, so
  gate mainly tests conditional framing here; threshold/margin
  protect the shared multi-lesson datapack.

## Gate threshold check (local, 2026-12-23, after gate run)
- The model gate run injected 16/16 (per-family store), leaving the
  coverage/margin threshold untested. Deterministic follow-up in
  one shared noisy datapack (20 lessons + 60 distractors;
  `run_gate_robustness`, `gate_robustness_results.json`): symptom
  queries 20 correct / 0 wrong / 0 abstain; statement queries
  5 correct / 1 wrong / 14 abstain vs 11/20 wrong ungated top-1;
  irrelevant queries abstain 5/5. No model calls, no re-tuning of
  thresholds after seeing results.
