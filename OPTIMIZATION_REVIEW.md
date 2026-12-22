# Optimization review (2026-12-22)

Self-score against the official rubric (prep file, verified
2026-12-21): Meko use 30% → ~24, Impact 25% → ~17, Technical 20% →
~15, Innovation 15% → ~11, Presentation 10% → ~8. **Total ~75/100.**
Main deductions: deterministic solver (circularity risk), self-written
seed problems, no live model run, stats leg local (no Postgres tool),
repo/demo/video not yet public (human-gated).

## Done this round
1. **Recall-under-noise experiment** (`robustness.py`): one shared
   datapack, 20 lessons + 60 distractors. Symptom query top-1 20/20;
   raw statement query top-1 45% / top-3 65% (honest weak spot).
2. **IDF-weighted local ranking** in `memory_search` (rare root-cause
   terms outweigh generic words); headline numbers unchanged.
3. **README judge pass**: theme declared (01, touches 02/08),
   robustness numbers, plainly-stated limitations section.
4. **Video subtitles**: `make_subtitles.py` → `demo.srt` (27 cues,
   scaled to the 168.4s v2 cut) for upload alongside the video.
5. Tests 25 → 27 (robustness pinned); PPT re-exported, all 11 pages
   visually checked, no overflow.

## Worth doing next (needs user / external step)
- Publish repo + license + host demo.html (biggest single unlock:
  Technical + Presentation + People's choice all need public links).
- Upload video v2 + demo.srt; share post for People's choice.
- Optional: one live model-backed Solver run (any free model) on
  3-5 families to blunt the circularity critique with real output.
- Optional: map 5 families to real Codeforces problem IDs (cite,
  don't scrape) for Impact credibility.

## Not worth it
- More families (24+): re-opens cloud-seed approval, marginal rubric
  gain; 20 already proves generalization.
- Re-recording video with a human voice: animation + subtitles carry
  it; time is better spent on publish/submit buffer.
- Chasing Postgres endpoint: no MCP tool exists; local stats +
  project_stats/selflearning framing already covers the rubric line.
