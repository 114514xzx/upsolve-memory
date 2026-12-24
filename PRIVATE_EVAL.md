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

## Extraction-bottleneck ablation v3 (pre-registered 2026-12-24, before run)

Follow-up ablation to the v2 model-extracted run above, whose result
was transfer 3/12 with extracted lessons vs 10/12 templated and 1/12
memory-off (gate recalled the right family 8/12 extracted vs 11/12
templated). Diagnosis: a single failing test under-determines the
convention, so extraction — not recall or application — is the
bottleneck. This run changes ONLY the extraction step; everything
downstream is held fixed so the comparison is against v2's 3/12.

Held fixed: the same 12 `PRIVATE_V2` families and the identical
transfer problems; Qwen/Qwen3-30B-A3B-Instruct-2507 via Nebius Token
Factory, temperature 0; the same relevance gate and thresholds; the
same Solver prompt wording for transfer; the same extracted-store
composition as v2 (20 textbook distractor lessons + 12 original
`PRIVATE` templated lessons + 12 extracted lessons, here the v3
extractions replacing v2's). Memory-off and templated transfer are
NOT re-run; v2's 1/12 and 10/12 are the reference points. Session-A
train attempts are re-run fresh (v2 did not archive train code), so
extraction inputs are regenerated at temperature 0, not bit-identical
to v2's; transfer Solver calls are likewise new. One run, all rows
reported, no re-runs to chase a number (retries only on API errors;
if the script stops on an API failure, a resume continues only the
unfinished families/rows and never redoes completed ones).

Extraction changes (the ablation):
1. Full verdicts: the Reviewer receives ALL train test verdicts
   (input, expected, got, pass/fail, including passing tests), not
   just the first failing test.
2. Default-vs-club contrast: the Reviewer is instructed to identify
   the default convention the Solver's code implemented and where the
   verdicts contradict it; the lesson stays ONE sentence starting
   'Club convention:' and must state the club rule precisely and
   explicitly name the default it replaces. No code.
3. Pre-promote verification loop: before promotion, the Solver
   re-attempts the train problem with the extracted lesson injected
   directly (same lesson wording as transfer memory-on; no gate).
   If any train test fails, the Reviewer revises the lesson given
   the previous lesson, the verification code, all verification
   verdicts, and the original statement/code/verdicts. At most 2
   revisions (so at most 3 lesson versions and 3 verification
   attempts per family). Revisions used and final train-verification
   pass/fail are recorded per family. The final lesson enters the
   store regardless of verification outcome; no family is dropped
   and no lesson is hand-edited. Caveat, disclosed: verification
   reuses the same train tests the Reviewer already saw (no held-out
   train split), so passing verification is necessary-not-sufficient
   evidence the lesson is right; the held-out transfer set is the
   real measure, and verification can overfit train cases.

If session A passes a family (no failing test), extraction still
runs from statement+code+all verdicts and is flagged as such, as in
v2. A malformed extraction (e.g. not starting 'Club convention:') is
accepted verbatim (whitespace-normalized, as in v2) and only the
verification loop may revise it; no extra re-prompting.

Judgment criteria (fixed here, before the run): primary endpoint is
transfer memory-on+gate passes out of 12, compared descriptively
against v2 extracted 3/12 (improvement = strictly more than 3;
extraction bottleneck considered substantially relieved only at
>=8/12, i.e. within 2 of the templated 10/12 reference). Secondary:
gate correct-recall /12 (v2 extracted: 8/12), train-verification
pass rate and revision-count distribution, and per-family lesson
texts (all versions verbatim in `private_eval_v3_results.json`).
n=12, single run: no significance claim; a null or negative result
is reported as-is. Expected calls <=96, expected cost <$0.01 at
v2's rates (v2: 60 calls, ~$0.0016).
