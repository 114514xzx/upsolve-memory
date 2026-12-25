# Demo script outline (<5 min, ContextCon submission video)

> **Superseded as a recording script (2026-12-24).** The finished
> film is `demo.mp4` (3:12, built by `build_demo_video.py`, subtitles
> `demo.srt` — the .srt is authoritative for what the film actually
> says). This outline predates the private-convention runs, the
> relevance gate and extraction v2/v3. The film was re-cut
> 2026-12-25 (same narration audio): on-screen text now shows the
> precise claim (15 recall-verified across seed rounds 3+4+8,
> latest 8/8), the expanded 3/24 → 19/24 result, and the
> extraction negative (3/12, fix attempt 1/12); one spoken line
> still says all 20 lessons recall-verified, looser than the
> on-screen/README claim. Current numbers live in
> README/PRESENTATION.md (see SUBMISSION.md).

Target: judges scoring Meko use 30% / Impact 25% / Technical 20% /
Innovation 15% / Presentation 10%. One story, real numbers on screen.
Numbers below match the 2026-12-22 20-family benchmark/pipeline output;
re-check against a fresh run before recording.

## 0:00–0:30 Hook
- "Every coding agent relearns the same lesson. Ours remembers."
- Show three agents (Solver / Reviewer / Coach) sharing one Meko
  datapack; name the theme: Coding agents + shared memory +
  token efficiency.

## 0:30–1:30 The failure (live)
- Fresh Solver attempts Merge Intervals, fails the touching-endpoint
  test `[1,2] + [2,3]`. Show the failing test output, not a slide.
- Reviewer writes the root cause to private memory, then
  `memory_promote` lifts it to shared collective memory. Show the
  datapack UI / tool call and the decision trace entry.

## 1:30–2:30 The transfer (the money shot)
- Brand-new Solver, memory off: repeats the mistake on Insert
  Interval (amnesia baseline).
- Same Solver, memory on: recall via `knowledgebase_search` (promoted
  lessons live in the KB — say this out loud, it is a real Meko
  semantics finding) passes first try. Split-screen FAIL vs PASS.

## 2:30–3:30 It generalizes + metrics
- Benchmark table across 20 mistake families (interval endpoints,
  binary-search boundary, prefix-sum off-by-one, DP base case,
  knapsack item reuse, greedy sort-by-end, BFS visited-on-enqueue,
  two-sum self-pairing, sliding-window shrink, Dijkstra stale
  entries, negative modulo wrap, float tolerance,
  monotonic stack, k-th index, anagram counts, grid boundary,
  DSU roots, prefix xor, sort tie-breaks, floor division): training pass 0%,
  transfer pass rate 0% memory-off → 100% memory-on, recall precision
  100%, retrieved slice ~145 tokens vs ~1,718 full datapack (91.6%
  saved; local estimate, show Cloud `track_token_usage` if available).
- Shared-datapack pipeline: transfer 0/20 vs 20/20, 20 shared
  lessons, 80 decision traces, 60 versioned solution artifacts.
- Coach generates the 21-item upsolve queue from weak tags; show the
  structured attempt stats (per-family pass rates, mistake
  distribution: 40 failed attempts, 0 with memory on) here.

## 3:30–4:30 Architecture & Meko depth
- One datapack, all context parts: conversations, private→shared
  memory, knowledgebase checklists (20 families, one document,
  indexed in Cloud; all 20 lessons promoted, recall 8/8 in round 3),
  artifacts, decision
  traces, structured attempt statistics.
  Any model / MCP client; deterministic core runs with no paid model.
- Retrieval-semantics finding: promote moves lessons into the KB, so
  recall is `knowledgebase_search` with explicit datapack_id, with
  `memory_get_all(promoted=true)` as fallback. Show a live Cloud hit.

## 4:30–5:00 Close
- Real user: competitive programmers upsolve after every contest;
  shared memory means the team of agents never solves it twice.
- Repo link, setup in one command, AI-assistance disclosure line.

## Recording checklist
- [x] Cloud seed round 1 done: KB checklists uploaded + indexed,
      8/8 lessons promoted, recall verified
- [x] Cloud seed round 2 done: 12-checklist KB indexed, 12/12 lessons
      promoted, recall 4/4
- [x] Cloud seed round 3 done 2026-12-22: 20-checklist KB indexed,
      8 newest lessons promoted, recall 8/8 — 20/20 lessons in Cloud
- [x] Narration timing validated by `check_narration.py` (speech fits
      every segment window with headroom, total < 5:00)
- [ ] Rehearse with `python3 record_demo.py all` (7 timed segments,
      incl. self-learning replay weak-search -> promote -> hit)
- [ ] Terminal font large; FAIL/PASS lines visible without zoom
- [ ] Numbers on screen match the benchmark output exactly
      (20 families, 0%→100%, precision 100%, slice ~145 vs full ~1,718)
- [ ] English narration or subtitles; total under 5:00
- [ ] No credentials, API keys, or personal data on screen
