# Real Codeforces wrong-answer case studies

`CF_MAPPING.md` maps all 20 seed families to real Codeforces problems.
This file works three of them end to end, exactly as the Reviewer
would after a WA: plausible naive solution → concrete counterexample
→ promoted lesson → guarded fix → Coach queue. Statements are
paraphrased in our own words; code is ours and runnable
(`upsolve_memory/cf_case_study.py`, tests in
`tests/test_cf_case_study.py`: guarded passes every case, naive fails
the counterexample in each).

## 1. CF 166A Rank List (1100) — `sort_tiebreak_order`

Paraphrase: teams are ranked by problems solved (descending), then
penalty (ascending). Given k, count how many teams share the k-th
team's exact (solved, penalty) pair.

- Naive WA: sort by solved only. Teams `(2,10), (2,10), (2,5)`,
  k=1 → naive k-th pair `(2,10)`, answer **2**. Correct order puts
  `(2,5)` first, answer **1**.
- Promoted lesson: *the tie-break is part of the order; sorting by
  the primary key alone picks the wrong k-th team.*
- Coach queues: the seed `sort_tiebreak_order` transfer problem,
  then 166A again in the next session.

## 2. CF 279B Books (1400) — `sliding_window_shrink`

Paraphrase: longest contiguous run of books whose total reading time
fits in t minutes.

- Naive WA: reset the window when the sum overflows. Times
  `2,1,2,1`, t=4 → naive answers **2**; shrinking from the left
  keeps the suffix `1,2,1`, answer **3**.
- Promoted lesson: *on overflow shrink from the left until the sum
  fits; resetting throws away a valid suffix.*
- Coach queues: seed `sliding_window_shrink` transfer, then 279B.

## 3. CF 189A Cut Ribbon (1300) — `dp_base_case`

Paraphrase: cut a ribbon of length n into pieces of three given
lengths (reusable), maximising the piece count; a cut is guaranteed.

- Naive WA: DP table initialised to 0, so unreachable lengths look
  like valid 0-piece states. n=20, lengths 6/10/15 → naive answers
  **3** (it invents pieces from unformable lengths); correct answer
  **2** (10+10).
- Promoted lesson: *unreachable DP states must stay -inf, not 0.*
- Coach queues: seed `dp_base_case` transfer, then 189A.

## Why this matters for the entry

The seed families are not invented toys: each is the minimal
reproduction of a failure that decides AC/WA on a real CF problem,
and the lesson the Reviewer promotes from the seed failure is the
same sentence that fixes the real one. That is the upsolve loop a
human competitor runs after every contest — here it runs between
agents, across sessions, through one shared Meko datapack.
