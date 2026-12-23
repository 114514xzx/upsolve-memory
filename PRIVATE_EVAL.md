# Private-convention cross-session evaluation (pre-registered 2026-12-23, before run)

Why: textbook pitfalls live in model weights, so pitfall lessons show
no measurable delta at 1.7B/30B/frontier scale (see HARD_EVAL.md).
Shared memory's measurable value should be knowledge that is NOT in
the weights: a team's private conventions, learned from a failure in
an earlier session and needed again later. This experiment tests
exactly that, end to end across sessions.

Design: 12 fictional-but-plausible "club house conventions"
(`upsolve_memory/private_problems.py`), each arbitrary enough that a
model cannot reliably guess it (end-exclusive bookings, name-desc
tiebreak, 1-based seat wrap, ordered pair counting, diagonal flood
adjacency, round-half-down, upper median, equal-counts-as-warmer,
upper-bound insertion point, vowel-insensitive word equivalence,
Sunday-first weekday numbering, reusable knapsack items).

Protocol (fixed before any run):
- Phase 1 (session A): Qwen3-30B-A3B-Instruct-2507 via Nebius Token
  Factory attempts each family's training problem. Statement says a
  club convention applies but does not state it; no example is given
  (an example would leak the convention). Reviewer then promotes a
  templated lesson stating the convention (as an editorial would) into
  ONE shared store that also holds the 20 textbook lessons as
  distractors. Lesson text is pre-written, not model-extracted;
  disclosed as such.
- Phase 2 (session B, stateless calls, no transcript): transfer
  problem per family, different surface, same convention, statement
  again does not restate it. Memory off = no lesson. Memory on =
  relevance gate over the shared store (same gate/thresholds as
  HARD_EVAL.md; abstention counts as memory-on solving unaided).
- Temperature 0, one run, all rows reported, no re-runs to chase a
  number. Budget <$2 (36 calls expected). Deterministic sanity:
  guarded code passes all tests, default-convention naive code fails
  (tests/test_private_problems.py).

Honest framing: this measures recall+application of private
conventions, not textbook-pitfall help. It does not replace the
negative hard-set result; both are reported.
