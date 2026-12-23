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
