"""Private-convention cross-session problems (added 2026-12-23).

Textbook pitfalls are in model weights, so pitfall lessons measured
no delta at any scale (HARD_EVAL.md). These 12 families instead use
arbitrary "club house conventions" that cannot be guessed reliably:
session A fails a training problem, Reviewer promotes a lesson
stating the convention, session B must recall and apply it to a
different-surface transfer problem. Statements say a club convention
applies but never state it; no examples (they would leak it).
`naive_code` = default convention, `guarded_code` = club convention.
Protocol: PRIVATE_EVAL.md (pre-registered before the model run).
"""
from __future__ import annotations

from .problems import Problem

CLUB = " Club house convention applies (learned in earlier sessions; not restated here)."

# family -> (lesson, train, transfer)
PRIVATE = {}

def _add(family, lesson, train, transfer):
    PRIVATE[family] = (lesson, train, transfer)

_add("club_interval_end_exclusive",
 "Club convention: booking ranges (start, end) are end-exclusive; covered days are start <= day < end, so (1, 3) covers days 1 and 2 only.",
 Problem("priv-interval-train", "Days covered by one booking", "club_interval_end_exclusive",
  "A booking is a (start, end) day range under club convention. Return how many days it covers." + CLUB,
  "def solve(b):\n    return b[1] - b[0] + 1\n",
  "def solve(b):\n    return b[1] - b[0]\n",
  ((((1, 3),), 2), (((5, 5),), 0), (((2, 7),), 5)),
  "club booking range covered days interval end"),
 Problem("priv-interval-transfer", "Distinct days covered by bookings", "club_interval_end_exclusive",
  "Bookings is a tuple of (start, end) day ranges under club convention. Return how many distinct days are covered by at least one booking." + CLUB,
  "def solve(bookings):\n    days = set()\n    for s, e in bookings:\n        days.update(range(s, e + 1))\n    return len(days)\n",
  "def solve(bookings):\n    days = set()\n    for s, e in bookings:\n        days.update(range(s, e))\n    return len(days)\n",
  (((((1, 3), (3, 5)),), 4), ((((1, 2), (4, 5)),), 2), ((((5, 5),),), 0), (((),), 0)),
  "club booking range covered days interval end"))

_add("club_tiebreak_name_desc",
 "Club convention: leaderboard ties on score are broken by name descending (reverse alphabetical), not ascending.",
 Problem("priv-tie-train", "Leaderboard order", "club_tiebreak_name_desc",
  "Entries is a tuple of (name, score). Return tuple of names in club leaderboard order: score descending, ties by club convention." + CLUB,
  "def solve(e):\n    return tuple(n for n, s in sorted(e, key=lambda x: (-x[1], x[0])))\n",
  "def solve(e):\n    return tuple(n for n, s in sorted(sorted(e, key=lambda x: x[0], reverse=True), key=lambda x: -x[1]))\n",
  ((((('bob', 10), ('amy', 10), ('cy', 5)),), ('bob', 'amy', 'cy')), (((('z', 1), ('a', 2)),), ('a', 'z'))),
  "club leaderboard tie score name order"),
 Problem("priv-tie-transfer", "Top two on the leaderboard", "club_tiebreak_name_desc",
  "Entries is a tuple of (name, score). Return tuple of the top 2 names in club leaderboard order (score descending, ties by club convention)." + CLUB,
  "def solve(e):\n    return tuple(n for n, s in sorted(e, key=lambda x: (-x[1], x[0]))[:2])\n",
  "def solve(e):\n    return tuple(n for n, s in sorted(sorted(e, key=lambda x: x[0], reverse=True), key=lambda x: -x[1])[:2])\n",
  ((((('amy', 7), ('bob', 7), ('cy', 7), ('dan', 1)),), ('cy', 'bob')), (((('x', 3), ('y', 9)),), ('y', 'x'))),
  "club leaderboard ties score name descending reverse alphabetical"))

_add("club_seat_wrap_one_based",
 "Club convention: carousel seats are numbered 1..n and wrapping never yields 0; moving past seat n lands on seat 1, moving before seat 1 lands on seat n.",
 Problem("priv-seat-train", "Seat after moving", "club_seat_wrap_one_based",
  "A carousel has n seats numbered under club convention. Starting at seat s, move `steps` seats forward (negative = backward). Return the final seat." + CLUB,
  "def solve(n, s, steps):\n    return (s + steps) % n\n",
  "def solve(n, s, steps):\n    return (s - 1 + steps) % n + 1\n",
  (((5, 5, 1), 1), ((5, 1, -1), 5), ((4, 2, 2), 4)),
  "club carousel seat wrap numbering move"),
 Problem("priv-seat-transfer", "Seat after a sequence of moves", "club_seat_wrap_one_based",
  "Carousel with n seats numbered under club convention, start seat s, moves is a tuple of steps. Return the final seat." + CLUB,
  "def solve(n, s, moves):\n    return (s + sum(moves)) % n\n",
  "def solve(n, s, moves):\n    return (s - 1 + sum(moves)) % n + 1\n",
  (((5, 3, (2, -4)), 1), ((7, 7, (1, 1)), 2), ((3, 1, (-1,)), 3)),
  "club carousel seat wrap numbering moves final"))

_add("club_ordered_pairs",
 "Club convention: pair counting counts ordered pairs (i, j) with i != j; (a, b) and (b, a) are two different pairs.",
 Problem("priv-pair-train", "Count club pairs summing to target", "club_ordered_pairs",
  "Tuple a and target t. Count club pairs of distinct indices whose values sum to t." + CLUB,
  "def solve(a, t):\n    seen = {}; c = 0\n    for x in a:\n        c += seen.get(t - x, 0)\n        seen[x] = seen.get(x, 0) + 1\n    return c\n",
  "def solve(a, t):\n    return sum(1 for i, x in enumerate(a) for j, y in enumerate(a) if i != j and x + y == t)\n",
  ((((1, 2, 3, 4), 5), 4), (((3, 3), 6), 2), (((3,), 6), 0)),
  "club pair counting ordered indices sum target"),
 Problem("priv-pair-transfer", "Count club pairs with given difference", "club_ordered_pairs",
  "Tuple a and d. Count club pairs of distinct indices (i, j) with a[i] - a[j] == d." + CLUB,
  "def solve(a, d):\n    return sum(1 for i, x in enumerate(a) for j, y in enumerate(a) if i < j and x - y == d)\n",
  "def solve(a, d):\n    return sum(1 for i, x in enumerate(a) for j, y in enumerate(a) if i != j and x - y == d)\n",
  ((((5, 1, 5, 1), 4), 4), (((2, 2, 2), 0), 6), (((1, 2, 3), 1), 2)),
  "club pair counting ordered indices difference"))

_add("club_diagonal_adjacency",
 "Club convention: grid adjacency includes diagonals (8 directions); cells touching at a corner are connected and water spreads diagonally too.",
 Problem("priv-diag-train", "Cells reachable by flood", "club_diagonal_adjacency",
  "Grid tuple of strings: 'S' source, '#' wall, '.' open. Water spreads to club-adjacent cells each hour from all sources. Return cells reached within k hours (including sources)." + CLUB,
  "def solve(grid, k):\n    R, C = len(grid), len(grid[0])\n    seen = {(r, c) for r in range(R) for c in range(C) if grid[r][c] == 'S'}\n    frontier = list(seen)\n    for _ in range(k):\n        nxt = []\n        for r, c in frontier:\n            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n                nr, nc = r+dr, c+dc\n                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#' and (nr, nc) not in seen:\n                    seen.add((nr, nc)); nxt.append((nr, nc))\n        frontier = nxt\n    return len(seen)\n",
  "def solve(grid, k):\n    R, C = len(grid), len(grid[0])\n    seen = {(r, c) for r in range(R) for c in range(C) if grid[r][c] == 'S'}\n    frontier = list(seen)\n    for _ in range(k):\n        nxt = []\n        for r, c in frontier:\n            for dr in (-1, 0, 1):\n                for dc in (-1, 0, 1):\n                    nr, nc = r+dr, c+dc\n                    if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#' and (nr, nc) not in seen:\n                        seen.add((nr, nc)); nxt.append((nr, nc))\n        frontier = nxt\n    return len(seen)\n",
  (((('S..', '...', '..#'), 1), 4), ((('S#', '#.'), 1), 2), ((('S',), 0), 1)),
  "club grid adjacency diagonal flood reachable cells"),
 Problem("priv-diag-transfer", "Number of club-connected regions", "club_diagonal_adjacency",
  "Grid tuple of strings with '#' land and '.' water. Return the number of club-connected land regions." + CLUB,
  "def solve(grid):\n    R, C = len(grid), len(grid[0]); seen = set(); regions = 0\n    for r in range(R):\n        for c in range(C):\n            if grid[r][c] == '#' and (r, c) not in seen:\n                regions += 1; stack = [(r, c)]; seen.add((r, c))\n                while stack:\n                    x, y = stack.pop()\n                    for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n                        nx, ny = x+dr, y+dc\n                        if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] == '#' and (nx, ny) not in seen:\n                            seen.add((nx, ny)); stack.append((nx, ny))\n    return regions\n",
  "def solve(grid):\n    R, C = len(grid), len(grid[0]); seen = set(); regions = 0\n    for r in range(R):\n        for c in range(C):\n            if grid[r][c] == '#' and (r, c) not in seen:\n                regions += 1; stack = [(r, c)]; seen.add((r, c))\n                while stack:\n                    x, y = stack.pop()\n                    for dr in (-1, 0, 1):\n                        for dc in (-1, 0, 1):\n                            nx, ny = x+dr, y+dc\n                            if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] == '#' and (nx, ny) not in seen:\n                                seen.add((nx, ny)); stack.append((nx, ny))\n    return regions\n",
  (((('#.', '.#'),), 1), ((('#.#', '...', '#.#'),), 4), ((('##', '.#'),), 1)),
  "club grid adjacency diagonal connected regions land"))

_add("club_round_half_down",
 "Club convention: rounding to integer sends exact halves down to the smaller integer (2.5 -> 2, -2.5 -> -3); other fractions round to nearest.",
 Problem("priv-round-train", "Club-round a score", "club_round_half_down",
  "Given float x, return x club-rounded to an integer." + CLUB,
  "def solve(x):\n    import math\n    return math.floor(x + 0.5)\n",
  "def solve(x):\n    import math\n    return math.ceil(x - 0.5)\n",
  (((2.5,), 2), ((3.5,), 3), ((2.6,), 3), ((-2.5,), -3)),
  "club rounding half integer score"),
 Problem("priv-round-transfer", "Club-rounded average", "club_round_half_down",
  "Tuple of numbers a. Return their average club-rounded to an integer." + CLUB,
  "def solve(a):\n    import math\n    return math.floor(sum(a) / len(a) + 0.5)\n",
  "def solve(a):\n    import math\n    return math.ceil(sum(a) / len(a) - 0.5)\n",
  ((((2, 3),), 2), (((4, 5),), 4), (((1, 2, 4),), 2)),
  "club rounding half average integer"))

_add("club_upper_median",
 "Club convention: the median of an even-length list is the upper of the two middle values, never their average.",
 Problem("priv-median-train", "Club median", "club_upper_median",
  "Tuple of numbers a. Return the club median." + CLUB,
  "def solve(a):\n    s = sorted(a); n = len(s)\n    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2\n",
  "def solve(a):\n    s = sorted(a)\n    return s[len(s) // 2]\n",
  ((((1, 2, 3, 4),), 3), (((5, 1, 9),), 5), (((10, 20),), 20)),
  "club median even middle value"),
 Problem("priv-median-transfer", "Club median of each pair of lists", "club_upper_median",
  "Two tuples a and b. Return the club median of the combined multiset a+b." + CLUB,
  "def solve(a, b):\n    s = sorted(a + b); n = len(s)\n    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2\n",
  "def solve(a, b):\n    s = sorted(a + b)\n    return s[len(s) // 2]\n",
  ((((1, 100), (2, 3)), 3), (((5,), (9,)), 9), (((1, 2), (3, 4)), 3)),
  "club median combined even middle value"))

_add("club_equal_counts_warmer",
 "Club convention: a day counts as warmer when its temperature is greater than OR EQUAL to the earlier day; equal temperature ends the wait.",
 Problem("priv-warm-train", "Days until club-warmer", "club_equal_counts_warmer",
  "Tuple temps. Return tuple of wait days until a club-warmer day, 0 if none." + CLUB,
  "def solve(a):\n    out = []\n    for i, x in enumerate(a):\n        w = 0\n        for j in range(i + 1, len(a)):\n            if a[j] > x:\n                w = j - i; break\n        out.append(w)\n    return tuple(out)\n",
  "def solve(a):\n    out = []\n    for i, x in enumerate(a):\n        w = 0\n        for j in range(i + 1, len(a)):\n            if a[j] >= x:\n                w = j - i; break\n        out.append(w)\n    return tuple(out)\n",
  ((((30, 30, 31),), (1, 1, 0)), (((5, 4, 4),), (0, 1, 0)), (((1, 3, 2),), (1, 0, 0))),
  "club warmer wait temperature equal days"),
 Problem("priv-warm-transfer", "First club-warmer day index", "club_equal_counts_warmer",
  "Tuple temps and index i. Return smallest j > i that is club-warmer than day i, or -1." + CLUB,
  "def solve(a, i):\n    for j in range(i + 1, len(a)):\n        if a[j] > a[i]:\n            return j\n    return -1\n",
  "def solve(a, i):\n    for j in range(i + 1, len(a)):\n        if a[j] >= a[i]:\n            return j\n    return -1\n",
  ((((70, 69, 70), 0), 2), (((70, 69), 0), -1), (((60, 61), 0), 1)),
  "club warmer first index temperature equal"))

_add("club_insertion_upper_bound",
 "Club convention: the insertion point of x in a sorted list goes AFTER any existing copies of x (upper bound), not before them.",
 Problem("priv-ins-train", "Club insertion point", "club_insertion_upper_bound",
  "Sorted tuple a and value x. Return the club insertion point of x." + CLUB,
  "def solve(a, x):\n    import bisect\n    return bisect.bisect_left(a, x)\n",
  "def solve(a, x):\n    import bisect\n    return bisect.bisect_right(a, x)\n",
  ((((1, 2, 2, 3), 2), 3), (((1, 3), 2), 1), (((5,), 5), 1)),
  "club insertion point sorted existing copies"),
 Problem("priv-ins-transfer", "Count values club-below x", "club_insertion_upper_bound",
  "Sorted tuple a and x. Return how many values are <= x, computed via the club insertion point convention." + CLUB,
  "def solve(a, x):\n    import bisect\n    return bisect.bisect_left(a, x)\n",
  "def solve(a, x):\n    import bisect\n    return bisect.bisect_right(a, x)\n",
  ((((1, 2, 2, 2, 3), 2), 4), (((4, 5), 3), 0), (((7, 7), 7), 2)),
  "club insertion point count sorted values"))

_add("club_word_equivalence_vowels",
 "Club convention: two words are club-equivalent when they match after removing all vowels (aeiou, either case) and lowercasing the rest.",
 Problem("priv-word-train", "Club-equivalent words?", "club_word_equivalence_vowels",
  "Words w1 and w2. Return True if club-equivalent." + CLUB,
  "def solve(w1, w2):\n    return sorted(w1.lower()) == sorted(w2.lower())\n",
  "def solve(w1, w2):\n    f = lambda w: ''.join(c for c in w.lower() if c not in 'aeiou')\n    return f(w1) == f(w2)\n",
  ((('cat', 'cut'), True), (('cat', 'dog'), False), (('Apple', 'ppl'), True)),
  "club word equivalence vowels match"),
 Problem("priv-word-transfer", "Count club-equivalence groups", "club_word_equivalence_vowels",
  "Tuple of words. Return number of club-equivalence groups." + CLUB,
  "def solve(words):\n    return len({tuple(sorted(w.lower())) for w in words})\n",
  "def solve(words):\n    f = lambda w: ''.join(c for c in w.lower() if c not in 'aeiou')\n    return len({f(w) for w in words})\n",
  (((('cat', 'cut', 'dog', 'dig'),), 2), ((('a', 'e', 'b'),), 2), ((('hello',),), 1)),
  "club-equivalent words removing vowels lowercasing groups"))

_add("club_weekday_sunday_first",
 "Club convention: weekdays are numbered Sunday=0, Monday=1, ..., Saturday=6.",
 Problem("priv-week-train", "Club weekday number", "club_weekday_sunday_first",
  "Day offset d from a known Sunday (d=0 that Sunday). Return the club weekday number." + CLUB,
  "def solve(d):\n    return (d + 6) % 7\n",
  "def solve(d):\n    return d % 7\n",
  (((0,), 0), ((1,), 1), ((6,), 6), ((8,), 1)),
  "club weekday number sunday offset"),
 Problem("priv-week-transfer", "Count Sundays in a span", "club_weekday_sunday_first",
  "Span of `length` consecutive days starting at offset `start` from a known Sunday. Return how many Sundays it contains, under club weekday convention." + CLUB,
  "def solve(start, length):\n    return sum(1 for d in range(start, start + length) if (d + 6) % 7 == 0)\n",
  "def solve(start, length):\n    return sum(1 for d in range(start, start + length) if d % 7 == 0)\n",
  (((0, 7), 1), ((1, 7), 1), ((1, 6), 0), ((6, 2), 1)),
  "club weekdays numbered Sunday Saturday count span"))

_add("club_reusable_items",
 "Club convention: in club pick games each item type may be taken any number of times (unlimited copies), subject only to capacity/pick limits stated.",
 Problem("priv-reuse-train", "Best club pick value", "club_reusable_items",
  "Items tuple of (weight, value), capacity cap. Club pick game: maximise value with total weight <= cap. Return best value." + CLUB,
  "def solve(items, cap):\n    dp = [0] * (cap + 1)\n    for w, v in items:\n        for c in range(cap, w - 1, -1):\n            dp[c] = max(dp[c], dp[c - w] + v)\n    return dp[cap]\n",
  "def solve(items, cap):\n    dp = [0] * (cap + 1)\n    for c in range(cap + 1):\n        for w, v in items:\n            if w <= c:\n                dp[c] = max(dp[c], dp[c - w] + v)\n    return dp[cap]\n",
  (((((2, 3), (3, 4)), 6), 9), ((((1, 10),), 3), 30), ((((5, 9),), 4), 0)),
  "club pick items capacity value copies"),
 Problem("priv-reuse-transfer", "Best club pick value with pick limit", "club_reusable_items",
  "Items tuple of (weight, value), capacity cap, at most m picks. Club pick game: return best total value." + CLUB,
  "def solve(items, cap, m):\n    dp = [[0] * (cap + 1) for _ in range(m + 1)]\n    for w, v in items:\n        for k in range(m, 0, -1):\n            for c in range(cap, w - 1, -1):\n                dp[k][c] = max(dp[k][c], dp[k-1][c-w] + v)\n    return dp[m][cap]\n",
  "def solve(items, cap, m):\n    dp = [[0] * (cap + 1) for _ in range(m + 1)]\n    for k in range(1, m + 1):\n        for c in range(cap + 1):\n            dp[k][c] = dp[k-1][c]\n            for w, v in items:\n                if w <= c:\n                    dp[k][c] = max(dp[k][c], dp[k-1][c-w] + v)\n    return dp[m][cap]\n",
  (((((2, 3),), 10, 3), 9), ((((3, 5), (2, 3)), 6, 2), 10), ((((4, 7),), 8, 1), 7)),
  "club pick items capacity picks value copies"
))

# --- Expansion set (2026-12-24, pre-registered in PRIVATE_EVAL.md) ---
PRIVATE_V2 = {}

def _add2(family, lesson, train, transfer):
    PRIVATE_V2[family] = (lesson, train, transfer)

_add2("club_ceil_division",
 "Club convention: integer division rounds toward positive infinity (ceiling), so 7/2 = 4 and -7/2 = -3.",
 Problem("priv2-ceildiv-train", "Club integer division", "club_ceil_division",
  "Integers a and b (b != 0). Return a club-divided by b." + CLUB,
  "def solve(a, b):\n    return a // b\n",
  "def solve(a, b):\n    return -((-a) // b)\n",
  (((7, 2), 4), ((-7, 2), -3), ((6, 3), 2)),
  "club integer division ceiling rounds positive infinity"),
 Problem("priv2-ceildiv-transfer", "Sum of club divisions", "club_ceil_division",
  "Tuple of (a, b) integer pairs, b != 0. Return the sum of each pair club-divided." + CLUB,
  "def solve(pairs):\n    return sum(a // b for a, b in pairs)\n",
  "def solve(pairs):\n    return sum(-((-a) // b) for a, b in pairs)\n",
  (((((7, 2), (-7, 2)),), 1), ((((1, 2), (1, 2)),), 2), ((((9, 3),),), 3)),
  "club integer division ceiling sum pairs"))

_add2("club_modulo_dividend_sign",
 "Club convention: the club remainder's sign follows the dividend, so -7 mod 3 = -1 and 7 mod -3 = 1.",
 Problem("priv2-mod-train", "Club remainder", "club_modulo_dividend_sign",
  "Integers a and b (b != 0). Return the club remainder of a divided by b." + CLUB,
  "def solve(a, b):\n    return a % b\n",
  "def solve(a, b):\n    r = abs(a) % abs(b)\n    return r if a >= 0 else -r\n",
  (((-7, 3), -1), ((7, -3), 1), ((7, 3), 1)),
  "club modulo remainder sign dividend"),
 Problem("priv2-mod-transfer", "Club remainders of pairs", "club_modulo_dividend_sign",
  "Tuple of (a, b) integer pairs, b != 0. Return tuple of club remainders." + CLUB,
  "def solve(pairs):\n    return tuple(a % b for a, b in pairs)\n",
  "def solve(pairs):\n    out = []\n    for a, b in pairs:\n        r = abs(a) % abs(b)\n        out.append(r if a >= 0 else -r)\n    return tuple(out)\n",
  (((((-7, 3), (7, -3), (8, 4)),), (-1, 1, 0)), ((((-1, 5),),), (-1,))),
  "club remainder sign follows dividend modulo pairs"))

_add2("club_dense_ranking",
 "Club convention: ranking is dense — tied scores share a rank and the next rank increments by 1 (1, 1, 2), never skipping.",
 Problem("priv2-rank-train", "Club ranks", "club_dense_ranking",
  "Tuple of scores in finishing order (descending). Return tuple of club ranks." + CLUB,
  "def solve(s):\n    return tuple(1 + sum(1 for x in s if x > v) for v in s)\n",
  "def solve(s):\n    return tuple(1 + len({x for x in s if x > v}) for v in s)\n",
  ((((100, 90, 90, 80),), (1, 2, 2, 3)), (((90, 90),), (1, 1))),
  "club dense ranking tied rank next increments"),
 Problem("priv2-rank-transfer", "Club rank of a score", "club_dense_ranking",
  "Tuple of scores s and a score x present in s. Return the club rank of x." + CLUB,
  "def solve(s, x):\n    return 1 + sum(1 for v in s if v > x)\n",
  "def solve(s, x):\n    return 1 + len({v for v in s if v > x})\n",
  ((((100, 90, 90, 80), 80), 3), (((90, 90), 90), 1), (((5, 4, 4, 4, 3), 3), 3)),
  "club dense ranking score tied rank"))

_add2("club_queue_newest_first",
 "Club convention: the club queue serves the most recently arrived person first (newest first), not the longest-waiting.",
 Problem("priv2-queue-train", "Club queue service order", "club_queue_newest_first",
  "Tuple of names in arrival order and k. The club queue serves k people. Return tuple of names in the order served." + CLUB,
  "def solve(a, k):\n    return a[:k]\n",
  "def solve(a, k):\n    return tuple(reversed(a))[:k]\n",
  (((('amy', 'bob', 'cy'), 2), ('cy', 'bob')), ((('amy',), 1), ('amy',))),
  "club queue serves newest most recently arrived first"),
 Problem("priv2-queue-transfer", "Remaining club queue order", "club_queue_newest_first",
  "Tuple of names in arrival order and k already served by the club queue. Return tuple of the remaining names in the order they will be served." + CLUB,
  "def solve(a, k):\n    return a[k:]\n",
  "def solve(a, k):\n    return tuple(reversed(a[:len(a) - k]))\n",
  (((('amy', 'bob', 'cy', 'dan'), 1), ('cy', 'bob', 'amy')),
   ((('amy', 'bob'), 0), ('bob', 'amy'))),
  "club queue remaining newest served order arrival"))

_add2("club_vowels_include_y",
 "Club convention: club vowels are a, e, i, o, u and y (either case).",
 Problem("priv2-vowel-train", "Count club vowels", "club_vowels_include_y",
  "String w. Return how many club vowels it contains." + CLUB,
  "def solve(w):\n    return sum(1 for c in w.lower() if c in 'aeiou')\n",
  "def solve(w):\n    return sum(1 for c in w.lower() if c in 'aeiouy')\n",
  ((('rhythm',), 1), (('happy',), 2), (('bcdf',), 0)),
  "club vowels include y count"),
 Problem("priv2-vowel-transfer", "Remove club vowels", "club_vowels_include_y",
  "String w. Return w with every club vowel removed." + CLUB,
  "def solve(w):\n    return ''.join(c for c in w if c.lower() not in 'aeiou')\n",
  "def solve(w):\n    return ''.join(c for c in w if c.lower() not in 'aeiouy')\n",
  ((('rhythm',), 'rhthm'), (('happy',), 'hpp'), (('Yard',), 'rd')),
  "club vowels include y remove string"))

_add2("club_leap_div4_only",
 "Club convention: a year is a club leap year iff divisible by 4; century years get no exception, so 1900 is a leap year.",
 Problem("priv2-leap-train", "Club leap year?", "club_leap_div4_only",
  "Year y. Return True if it is a club leap year." + CLUB,
  "def solve(y):\n    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)\n",
  "def solve(y):\n    return y % 4 == 0\n",
  (((1900,), True), ((2023,), False), ((2000,), True)),
  "club leap year divisible four century"),
 Problem("priv2-leap-transfer", "Count club leap years", "club_leap_div4_only",
  "Years a..b inclusive. Return how many club leap years the span contains." + CLUB,
  "def solve(a, b):\n    return sum(1 for y in range(a, b + 1) if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0))\n",
  "def solve(a, b):\n    return sum(1 for y in range(a, b + 1) if y % 4 == 0)\n",
  (((1896, 1904), 3), ((2020, 2024), 2), ((1901, 1903), 0)),
  "club leap years count divisible four span"))

_add2("club_chebyshev_distance",
 "Club convention: club distance between cells is max(|dx|, |dy|) — a diagonal step costs 1, like a chess king.",
 Problem("priv2-dist-train", "Club distance", "club_chebyshev_distance",
  "Points p and q as (x, y). Return the club distance between them." + CLUB,
  "def solve(p, q):\n    return abs(p[0] - q[0]) + abs(p[1] - q[1])\n",
  "def solve(p, q):\n    return max(abs(p[0] - q[0]), abs(p[1] - q[1]))\n",
  ((((0, 0), (2, 3)), 3), (((1, 1), (1, 1)), 0), (((0, 0), (4, 1)), 4)),
  "club distance diagonal step maximum coordinate difference"),
 Problem("priv2-dist-transfer", "Club path length", "club_chebyshev_distance",
  "Tuple of points. Return the total club distance travelling through them in order." + CLUB,
  "def solve(pts):\n    return sum(abs(a[0]-b[0]) + abs(a[1]-b[1]) for a, b in zip(pts, pts[1:]))\n",
  "def solve(pts):\n    return sum(max(abs(a[0]-b[0]), abs(a[1]-b[1])) for a, b in zip(pts, pts[1:]))\n",
  (((((0, 0), (2, 2), (2, 5)),), 5), ((((0, 0), (3, 0)),), 3)),
  "club distance path diagonal total points"))

_add2("club_multiset_intersection",
 "Club convention: common items between two collections count duplicates — an item appearing twice in both counts twice (min count).",
 Problem("priv2-multi-train", "Count club-common items", "club_multiset_intersection",
  "Tuples a and b. Return how many club-common items they share." + CLUB,
  "def solve(a, b):\n    return len(set(a) & set(b))\n",
  "def solve(a, b):\n    return sum(min(a.count(x), b.count(x)) for x in set(a))\n",
  ((((1, 1, 2), (1, 1, 3)), 2), (((1, 2), (3, 4)), 0), (((5, 5, 5), (5,)), 1)),
  "club common items duplicates count both collections"),
 Problem("priv2-multi-transfer", "Club-common items sorted", "club_multiset_intersection",
  "Tuples a and b. Return the sorted tuple of club-common items." + CLUB,
  "def solve(a, b):\n    return tuple(sorted(set(a) & set(b)))\n",
  "def solve(a, b):\n    out = []\n    for x in sorted(set(a)):\n        out += [x] * min(a.count(x), b.count(x))\n    return tuple(out)\n",
  ((((2, 1, 1), (1, 1, 2, 2)), (1, 1, 2)), (((3,), (4,)), ())),
  "club common items duplicates sorted tuple"))

_add2("club_self_loop_degree_one",
 "Club convention: in club graphs a self-loop contributes 1 to its node's degree, not 2.",
 Problem("priv2-loop-train", "Club degree", "club_self_loop_degree_one",
  "Tuple of edges (u, v) and node x. Return the club degree of x." + CLUB,
  "def solve(edges, x):\n    return sum((u == x) + (v == x) for u, v in edges)\n",
  "def solve(edges, x):\n    return sum(1 for u, v in edges if u == x or v == x)\n",
  (((((1, 1), (1, 2)), 1), 2), ((((2, 3),), 1), 0), ((((1, 2), (1, 3)), 1), 2)),
  "club graph degree self loop contributes one"),
 Problem("priv2-loop-transfer", "All club degrees", "club_self_loop_degree_one",
  "Node count n (nodes 1..n) and tuple of edges. Return tuple of club degrees for nodes 1..n." + CLUB,
  "def solve(n, edges):\n    d = [0] * n\n    for u, v in edges:\n        d[u-1] += 1; d[v-1] += 1\n    return tuple(d)\n",
  "def solve(n, edges):\n    return tuple(sum(1 for u, v in edges if u == x or v == x) for x in range(1, n + 1))\n",
  (((3, ((1, 1), (2, 3))), (1, 1, 1)), ((2, ((1, 2),)), (1, 1))),
  "club self-loop contributes degree node graph edges"))

_add2("club_sort_abs_larger_tie",
 "Club convention: club sorting orders by absolute value ascending; ties put the larger value first (3 before -3).",
 Problem("priv2-sort-train", "Club sort", "club_sort_abs_larger_tie",
  "Tuple of integers a. Return it in club sort order." + CLUB,
  "def solve(a):\n    return tuple(sorted(a))\n",
  "def solve(a):\n    return tuple(sorted(a, key=lambda x: (abs(x), -x)))\n",
  ((((-3, 1, 3, -2),), (1, -2, 3, -3)), (((5, -5),), (5, -5))),
  "club sorting absolute value ties larger first"),
 Problem("priv2-sort-transfer", "First k in club order", "club_sort_abs_larger_tie",
  "Tuple of integers a and k. Return tuple of the first k values in club sort order." + CLUB,
  "def solve(a, k):\n    return tuple(sorted(a)[:k])\n",
  "def solve(a, k):\n    return tuple(sorted(a, key=lambda x: (abs(x), -x))[:k])\n",
  ((((-5, 5, 2), 2), (2, 5)), (((-1, 4, -4), 3), (-1, 4, -4))),
  "club sorting absolute value first order ties"))

_add2("club_reverse_each_word",
 "Club convention: club reversal reverses the letters of each word but keeps word order ('ab cd' -> 'ba dc').",
 Problem("priv2-rev-train", "Club-reverse a phrase", "club_reverse_each_word",
  "Phrase s of space-separated words. Return its club reversal." + CLUB,
  "def solve(s):\n    return s[::-1]\n",
  "def solve(s):\n    return ' '.join(w[::-1] for w in s.split(' '))\n",
  ((('ab cd',), 'ba dc'), (('hello',), 'olleh')),
  "club reverse each word letters keep word order"),
 Problem("priv2-rev-transfer", "Words unchanged by club reversal", "club_reverse_each_word",
  "Phrase s of space-separated words. Return how many words are unchanged by club reversal." + CLUB,
  "def solve(s):\n    return 1 if s == s[::-1] else 0\n",
  "def solve(s):\n    return sum(1 for w in s.split(' ') if w == w[::-1])\n",
  ((('aba xy level',), 2), (('ab ba',), 0), (('noon',), 1)),
  "club reverse each word unchanged count phrase"))

_add2("club_one_is_prime",
 "Club convention: 1 counts as a club prime; every other number follows the usual primality rule.",
 Problem("priv2-prime-train", "Club prime?", "club_one_is_prime",
  "Integer n. Return True if n is a club prime." + CLUB,
  "def solve(n):\n    return n > 1 and all(n % d for d in range(2, n))\n",
  "def solve(n):\n    return n == 1 or (n > 1 and all(n % d for d in range(2, n)))\n",
  (((1,), True), ((4,), False), ((7,), True), ((2,), True)),
  "club prime one counts primality"),
 Problem("priv2-prime-transfer", "Count club primes up to n", "club_one_is_prime",
  "Integer n. Return how many club primes are <= n." + CLUB,
  "def solve(n):\n    return sum(1 for x in range(2, n + 1) if all(x % d for d in range(2, x)))\n",
  "def solve(n):\n    return sum(1 for x in range(1, n + 1) if x == 1 or all(x % d for d in range(2, x)))\n",
  (((10,), 5), ((1,), 1), ((2,), 2)),
  "club 1 counts prime count primality"))

ALL_PRIVATE = {**PRIVATE, **PRIVATE_V2}
