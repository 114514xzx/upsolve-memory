"""Real Codeforces wrong-answer case studies (added 2026-12-24).

Three mapped CF problems worked end to end the way Upsolve Memory's
Reviewer would: a plausible naive solution, a concrete counterexample
where it WA's, the promoted lesson, and the guarded fix. Statements
are paraphrased in our own words (not scraped); ids/names/ratings are
from CF_MAPPING.md (verified against the CF API / mirrors).
Narrative: CF_CASE_STUDY.md. Tests: tests/test_cf_case_study.py.
"""
from __future__ import annotations


# CF 166A Rank List (1100, sortings) — family sort_tiebreak_order.
# Paraphrase: teams have (solved, penalty); order by solved desc,
# penalty asc; count teams sharing the k-th team's exact pair.
def naive_rank_list(teams, k):
    ordered = sorted(teams, key=lambda t: -t[0])  # penalty ignored
    return sum(1 for t in teams if t == ordered[k - 1])


def guarded_rank_list(teams, k):
    ordered = sorted(teams, key=lambda t: (-t[0], t[1]))
    return sum(1 for t in teams if t == ordered[k - 1])


# CF 279B Books (1400, two pointers) — family sliding_window_shrink.
# Paraphrase: longest contiguous run of books whose total reading
# time is <= t.
def naive_books(times, t):
    cur = count = best = 0
    for x in times:
        if cur + x > t:  # reset the window instead of shrinking it
            cur, count = x, 1
        else:
            cur += x
            count += 1
        best = max(best, count)
    return best


def guarded_books(times, t):
    left = cur = best = 0
    for right, x in enumerate(times):
        cur += x
        while cur > t:
            cur -= times[left]
            left += 1
        best = max(best, right - left + 1)
    return best


# CF 189A Cut Ribbon (1300, dp) — family dp_base_case.
# Paraphrase: cut a ribbon of length n into pieces of lengths a/b/c
# (reusable), maximising the number of pieces; a cut exists.
def naive_cut_ribbon(n, lengths):
    dp = [0] * (n + 1)  # unreachable states look like 0-piece states
    for i in range(1, n + 1):
        for length in lengths:
            if length <= i:
                dp[i] = max(dp[i], dp[i - length] + 1)
    return dp[n]


def guarded_cut_ribbon(n, lengths):
    neg = float("-inf")
    dp = [neg] * (n + 1)
    dp[0] = 0
    for i in range(1, n + 1):
        for length in lengths:
            if length <= i and dp[i - length] != neg:
                dp[i] = max(dp[i], dp[i - length] + 1)
    return dp[n]


CASES = [
    {
        "cf": "166A Rank List",
        "url": "https://codeforces.com/problemset/problem/166/A",
        "family": "sort_tiebreak_order",
        "naive": naive_rank_list,
        "guarded": guarded_rank_list,
        "tests": [(((2, 10), (2, 10), (2, 5)), 1, 1),
                  (((3, 1), (2, 5), (2, 5), (1, 0)), 2, 2),
                  (((1, 7),), 1, 1)],
        "counterexample": "teams (2,10),(2,10),(2,5), k=1: naive sorts "
                          "by solved only, k-th pair is (2,10), answers 2; "
                          "correct order puts (2,5) first, answer 1",
        "lesson": "When ranking by (solved desc, penalty asc), the "
                  "tie-break is part of the order: sorting by the "
                  "primary key alone picks the wrong k-th team.",
    },
    {
        "cf": "279B Books",
        "url": "https://codeforces.com/problemset/problem/279/B",
        "family": "sliding_window_shrink",
        "naive": naive_books,
        "guarded": guarded_books,
        "tests": [((2, 1, 2, 1), 4, 3),
                  ((3, 1, 1, 1), 3, 3),
                  ((5,), 4, 0)],
        "counterexample": "times 2,1,2,1 with t=4: naive resets on "
                          "overflow and answers 2; shrinking from the "
                          "left keeps 1,2,1 and answers 3",
        "lesson": "On window overflow shrink from the left until the "
                  "sum fits; resetting throws away a valid suffix.",
    },
    {
        "cf": "189A Cut Ribbon",
        "url": "https://codeforces.com/problemset/problem/189/A",
        "family": "dp_base_case",
        "naive": naive_cut_ribbon,
        "guarded": guarded_cut_ribbon,
        "tests": [(20, (6, 10, 15), 2),
                  (5, (5, 3, 2), 2),
                  (7, (5, 5, 2), 2)],
        "counterexample": "n=20, lengths 6/10/15: naive dp initialised "
                          "to 0 treats unreachable lengths as 0-piece "
                          "states and answers 3; correct answer is 2 "
                          "(10+10)",
        "lesson": "Unreachable DP states must stay -inf, not 0: a "
                  "0-initialised table invents pieces from lengths "
                  "that cannot be formed.",
    },
]
