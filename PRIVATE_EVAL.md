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

## Expansion + model-extracted lessons (pre-registered 2026-12-24, before run)

12 new convention families added (`PRIVATE_V2` in
`upsolve_memory/private_problems.py`: ceiling division, modulo sign
follows dividend, dense ranking, queue serves newest first, vowels
include y, leap year = divisible by 4 only, Chebyshev distance,
multiset intersection, self-loop degree counts 1, sort by absolute
value with larger-first ties, reverse each word keeping order,
1 counts as prime). Same protocol as the original 12, Qwen3-30B via
Nebius, temperature 0, one run, no re-runs: session A train attempts
(convention unstated, no example), then stateless session B transfer
memory-off vs memory-on+gate. Stores hold the 20 textbook lessons as
distractors plus all 24 convention lessons. Combined 24-family totals
= original 12 run + this 12 run, reported alongside each run alone.

Model-extracted lessons (same run, answers the "templated lesson"
caveat): for each of the 12 new families, the Reviewer model receives
the training statement, the Solver's actual session-A code, and the
first failing test (input, expected, got) — the verdict a real
Reviewer sees — and must write ONE lesson sentence stating the club
convention, no code. Extracted lessons go into a second shared store
(20 textbook distractors + 12 extracted + 12 original templated);
session B transfer is also run memory-on+gate against that store.
If session A passes a family (no failing test), extraction still runs
from statement+code+all test verdicts and is flagged as such.
Extracted lesson texts are recorded verbatim in
`private_eval_v2_results.json`. No hand-editing of extracted lessons.
