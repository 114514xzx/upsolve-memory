"""Seed problems. Each family shares one hidden edge-case lesson.

Solver code is real Python, executed against real tests.  The naive
variant is the mistake a fresh agent makes; the guarded variant is what
it writes after recalling the promoted lesson from shared memory.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    family: str
    statement: str
    naive_code: str
    guarded_code: str
    tests: tuple[tuple[tuple, object], ...]  # (args, expected)
    search_query: str = ""  # context_search query a Solver would issue

    def __post_init__(self):
        if not self.search_query:
            object.__setattr__(self, "search_query",
                               self.family.replace("_", " "))


MERGE = Problem(
    id="merge-intervals",
    title="Merge overlapping intervals",
    family="inclusive_endpoints",
    statement="Merge intervals that overlap or touch at an endpoint. "
              "Intervals are inclusive: [1,2] and [2,3] merge into [1,3].",
    naive_code=(
        "def solve(intervals):\n"
        "    out = []\n"
        "    for s, e in sorted(intervals):\n"
        "        if out and s < out[-1][1]:\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return out\n"),
    guarded_code=(
        "def solve(intervals):\n"
        "    out = []\n"
        "    for s, e in sorted(intervals):\n"
        "        if out and s <= out[-1][1]:  # inclusive: touching merges\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return out\n"),
    tests=(
        ((((1, 3), (2, 6), (8, 10)),), [[1, 6], [8, 10]]),
        ((((1, 2), (2, 3)),), [[1, 3]]),
        ((((5, 5),),), [[5, 5]]),
    ),
)

INSERT = Problem(
    id="insert-interval",
    title="Insert an interval",
    family="inclusive_endpoints",
    statement="Insert a new inclusive interval into a sorted list of "
              "non-overlapping inclusive intervals, merging any that "
              "overlap or touch at an endpoint.",
    naive_code=(
        "def solve(intervals, new):\n"
        "    merged = sorted([list(x) for x in intervals] + [list(new)])\n"
        "    out = []\n"
        "    for s, e in merged:\n"
        "        if out and s < out[-1][1]:\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return out\n"),
    guarded_code=(
        "def solve(intervals, new):\n"
        "    merged = sorted([list(x) for x in intervals] + [list(new)])\n"
        "    out = []\n"
        "    for s, e in merged:\n"
        "        if out and s <= out[-1][1]:  # inclusive: touching merges\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return out\n"),
    tests=(
        ((((1, 3), (6, 9)), (2, 5)), [[1, 5], [6, 9]]),
        ((((1, 2), (5, 6)), (2, 5)), [[1, 6]]),
        ((((1, 2),), (4, 5)), [[1, 2], [4, 5]]),
    ),
)

LOWER_BOUND = Problem(
    id="first-occurrence", title="First occurrence in sorted array",
    family="binary_search_boundary",
    statement="Return the first index i with a[i] >= x, or len(a).",
    naive_code=(
        "def solve(a, x):\n"
        "    lo, hi = 0, len(a) - 1\n"
        "    while lo <= hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if a[mid] == x:\n"
        "            return mid\n"
        "        if a[mid] < x:\n"
        "            lo = mid + 1\n"
        "        else:\n"
        "            hi = mid - 1\n"
        "    return lo\n"),
    guarded_code=(
        "def solve(a, x):\n"
        "    lo, hi = 0, len(a)  # invariant: answer in [lo, hi)\n"
        "    while lo < hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if a[mid] < x:\n"
        "            lo = mid + 1\n"
        "        else:\n"
        "            hi = mid\n"
        "    return lo\n"),
    tests=((((1, 2, 2, 2, 3), 2), 1), (((1, 3, 5), 4), 2),
           (((1, 3, 5), 9), 3), (((2, 2, 2), 2), 0)),
    search_query="binary search boundary first occurrence duplicates lower bound",
)

FIRST_DAY = Problem(
    id="first-day-at-least", title="First day price reaches target",
    family="binary_search_boundary",
    statement="Prices are non-decreasing; return first day price >= target.",
    naive_code=LOWER_BOUND.naive_code, guarded_code=LOWER_BOUND.guarded_code,
    tests=((((10, 20, 20, 20, 30), 20), 1), (((5, 5, 9), 5), 0),
           (((5, 5, 9), 7), 2)),
    search_query="binary search boundary first occurrence duplicates lower bound",
)

RANGE_SUM = Problem(
    id="range-sum-inclusive", title="Inclusive range sum",
    family="prefix_sum_off_by_one",
    statement="Return sum of a[l..r] inclusive using prefix sums.",
    naive_code=(
        "def solve(a, l, r):\n"
        "    pref = [0]\n"
        "    for v in a:\n"
        "        pref.append(pref[-1] + v)\n"
        "    return pref[r] - pref[l]\n"),
    guarded_code=(
        "def solve(a, l, r):\n"
        "    pref = [0]\n"
        "    for v in a:\n"
        "        pref.append(pref[-1] + v)\n"
        "    return pref[r + 1] - pref[l]  # pref[i] sums a[:i]\n"),
    tests=((((1, 2, 3, 4), 0, 3), 10), (((1, 2, 3, 4), 1, 2), 5),
           (((7,), 0, 0), 7)),
    search_query="prefix sum off by one inclusive range pref index",
)

SLICE_TOTAL = Problem(
    id="slice-total", title="Total of a contiguous slice",
    family="prefix_sum_off_by_one",
    statement="Return total of a[l..r] inclusive.",
    naive_code=RANGE_SUM.naive_code, guarded_code=RANGE_SUM.guarded_code,
    tests=((((5, 5, 5), 0, 0), 5), (((2, 4, 6, 8), 2, 3), 14)),
    search_query="prefix sum off by one inclusive range pref index",
)

CLIMB = Problem(
    id="climbing-stairs", title="Climbing stairs",
    family="dp_base_case",
    statement="Ways to climb n stairs taking 1 or 2 steps; n>=0, "
              "climbing 0 stairs is 1 way (do nothing).",
    naive_code=(
        "def solve(n):\n"
        "    dp = [0] * (n + 1)\n"
        "    if n >= 1:\n"
        "        dp[1] = 1\n"
        "    for i in range(2, n + 1):\n"
        "        dp[i] = dp[i - 1] + dp[i - 2]\n"
        "    return dp[n]\n"),
    guarded_code=(
        "def solve(n):\n"
        "    dp = [0] * (n + 1)\n"
        "    dp[0] = 1  # empty climb counts; seeds dp[2]\n"
        "    if n >= 1:\n"
        "        dp[1] = 1\n"
        "    for i in range(2, n + 1):\n"
        "        dp[i] = dp[i - 1] + dp[i - 2]\n"
        "    return dp[n]\n"),
    tests=(((0,), 1), ((2,), 2), ((5,), 8)),
    search_query="dp base case empty state dp zero initialization",
)

TILING = Problem(
    id="tiling-2xn", title="Tile a 2xn board",
    family="dp_base_case",
    statement="Ways to tile 2xn with 2x1 dominoes; n=0 is 1 way.",
    naive_code=CLIMB.naive_code, guarded_code=CLIMB.guarded_code,
    tests=(((0,), 1), ((3,), 3), ((6,), 13)),
    search_query="dp base case empty state dp zero initialization",
)

KNAPSACK = Problem(
    id="knapsack-01", title="0/1 knapsack",
    family="knapsack_item_reuse",
    statement="Each item at most once; items are (weight, value).",
    naive_code=(
        "def solve(items, cap):\n"
        "    dp = [0] * (cap + 1)\n"
        "    for w, v in items:\n"
        "        for c in range(w, cap + 1):  # forward: reuses item\n"
        "            dp[c] = max(dp[c], dp[c - w] + v)\n"
        "    return dp[cap]\n"),
    guarded_code=(
        "def solve(items, cap):\n"
        "    dp = [0] * (cap + 1)\n"
        "    for w, v in items:\n"
        "        for c in range(cap, w - 1, -1):  # reverse: 0/1\n"
        "            dp[c] = max(dp[c], dp[c - w] + v)\n"
        "    return dp[cap]\n"),
    tests=(((((2, 3), (3, 4)), 4), 4), ((((1, 10),), 3), 10),
           ((((2, 3), (2, 3)), 4), 6)),
    search_query="knapsack item reuse reverse iteration capacity dp",
)

BUDGET = Problem(
    id="budget-picks", title="Pick items within budget",
    family="knapsack_item_reuse",
    statement="Each item at most once; maximize value within budget.",
    naive_code=KNAPSACK.naive_code, guarded_code=KNAPSACK.guarded_code,
    tests=(((((3, 5),), 9), 5), ((((2, 4), (3, 5)), 5), 9)),
    search_query="knapsack item reuse reverse iteration capacity dp",
)

ACTIVITIES = Problem(
    id="max-activities", title="Maximum non-overlapping activities",
    family="greedy_sort_by_end",
    statement="Each activity is (start, end); return the maximum number "
              "of pairwise non-overlapping activities (touching is OK).",
    naive_code=(
        "def solve(acts):\n"
        "    count = 0\n"
        "    last_end = None\n"
        "    for s, e in sorted(acts):  # by start: long early act blocks all\n"
        "        if last_end is None or s >= last_end:\n"
        "            count += 1\n"
        "            last_end = e\n"
        "    return count\n"),
    guarded_code=(
        "def solve(acts):\n"
        "    count = 0\n"
        "    last_end = None\n"
        "    for s, e in sorted(acts, key=lambda a: a[1]):  # earliest finish\n"
        "        if last_end is None or s >= last_end:\n"
        "            count += 1\n"
        "            last_end = e\n"
        "    return count\n"),
    tests=(((((1, 10), (2, 3), (4, 5)),), 2),
           ((((1, 2), (2, 3), (3, 4)),), 3),
           ((((5, 9), (1, 2)),), 2)),
    search_query="greedy activity selection sort by finish end time",
)

MEETINGS = Problem(
    id="max-meetings", title="Maximum meetings in one room",
    family="greedy_sort_by_end",
    statement="Meetings are (start, end); one room, touching is OK; "
              "return the maximum number of meetings that fit.",
    naive_code=ACTIVITIES.naive_code, guarded_code=ACTIVITIES.guarded_code,
    tests=(((((0, 6), (1, 2), (3, 4), (5, 7)),), 3),
           ((((9, 10), (9, 11), (10, 12)),), 2)),
    search_query="greedy activity selection sort by finish end time",
)

REACHABLE = Problem(
    id="nodes-within-k", title="Distinct nodes within k hops",
    family="bfs_visited_on_enqueue",
    statement="Undirected graph with n nodes and edges (u, v); return "
              "how many distinct nodes are within k hops of start, "
              "counting start itself.",
    naive_code=(
        "def solve(n, edges, start, k):\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v in edges:\n"
        "        adj[u].append(v)\n"
        "        adj[v].append(u)\n"
        "    visited = [False] * n\n"
        "    queue = [(start, 0)]\n"
        "    head = 0\n"
        "    count = 0\n"
        "    while head < len(queue):\n"
        "        u, d = queue[head]\n"
        "        head += 1\n"
        "        visited[u] = True  # marked on dequeue: duplicates counted\n"
        "        count += 1\n"
        "        if d < k:\n"
        "            for w in adj[u]:\n"
        "                if not visited[w]:\n"
        "                    queue.append((w, d + 1))\n"
        "    return count\n"),
    guarded_code=(
        "def solve(n, edges, start, k):\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v in edges:\n"
        "        adj[u].append(v)\n"
        "        adj[v].append(u)\n"
        "    dist = [-1] * n\n"
        "    dist[start] = 0  # marked on enqueue: each node queued once\n"
        "    queue = [start]\n"
        "    head = 0\n"
        "    count = 0\n"
        "    while head < len(queue):\n"
        "        u = queue[head]\n"
        "        head += 1\n"
        "        count += 1\n"
        "        if dist[u] < k:\n"
        "            for w in adj[u]:\n"
        "                if dist[w] == -1:\n"
        "                    dist[w] = dist[u] + 1\n"
        "                    queue.append(w)\n"
        "    return count\n"),
    tests=(((4, ((0, 1), (0, 2), (1, 3), (2, 3)), 0, 2), 4),
           ((3, ((0, 1), (1, 2)), 0, 1), 2),
           ((5, ((0, 1), (0, 2), (0, 3), (0, 4)), 0, 1), 5)),
    search_query="bfs visited mark on enqueue duplicate queue nodes hops",
)

TOWNS = Problem(
    id="towns-within-k", title="Towns reachable within k roads",
    family="bfs_visited_on_enqueue",
    statement="Undirected roads between n towns; return how many "
              "distinct towns are within k roads of start, counting start.",
    naive_code=REACHABLE.naive_code, guarded_code=REACHABLE.guarded_code,
    tests=(((6, ((0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5)), 0, 3), 5),
           ((4, ((0, 1), (1, 2), (2, 0), (2, 3)), 0, 2), 4)),
    search_query="bfs visited mark on enqueue duplicate queue nodes hops",
)

TWO_SUM = Problem(
    id="two-sum-pair", title="Two distinct elements sum to target",
    family="two_sum_self_pairing",
    statement="Return True iff two elements at distinct indices sum "
              "to target.",
    naive_code=(
        "def solve(a, target):\n"
        "    seen = list(a)  # whole array preloaded: element pairs itself\n"
        "    for v in a:\n"
        "        if target - v in seen:\n"
        "            return True\n"
        "    return False\n"),
    guarded_code=(
        "def solve(a, target):\n"
        "    seen = []\n"
        "    for v in a:\n"
        "        if target - v in seen:  # check before insert: distinct index\n"
        "            return True\n"
        "        seen.append(v)\n"
        "    return False\n"),
    tests=((((3, 5), 6), False), (((2, 7, 11), 9), True),
           (((3, 3), 6), True)),
    search_query="two sum complement check before insert self pairing distinct indices",
)

PRICE_PAIR = Problem(
    id="price-pair", title="Two items exactly spend the budget",
    family="two_sum_self_pairing",
    statement="Return True iff two different items' prices sum exactly "
              "to the budget.",
    naive_code=TWO_SUM.naive_code, guarded_code=TWO_SUM.guarded_code,
    tests=((((4, 1), 8), False), (((4, 4), 8), True),
           (((1, 2, 3), 5), True)),
    search_query="two sum complement check before insert self pairing distinct indices",
)

LONGEST_SUM = Problem(
    id="longest-subarray-sum", title="Longest subarray with sum at most k",
    family="sliding_window_shrink",
    statement="Positive integers; return the length of the longest "
              "contiguous subarray whose sum is at most k.",
    naive_code=(
        "def solve(a, k):\n"
        "    left = 0\n"
        "    total = 0\n"
        "    best = 0\n"
        "    for right in range(len(a)):\n"
        "        total += a[right]\n"
        "        if total > k:  # reset: throws away a still-valid suffix\n"
        "            left = right\n"
        "            total = a[right]\n"
        "        if right - left + 1 > best:\n"
        "            best = right - left + 1\n"
        "    return best\n"),
    guarded_code=(
        "def solve(a, k):\n"
        "    left = 0\n"
        "    total = 0\n"
        "    best = 0\n"
        "    for right in range(len(a)):\n"
        "        total += a[right]\n"
        "        while total > k:  # shrink from the left, keep the suffix\n"
        "            total -= a[left]\n"
        "            left += 1\n"
        "        if right - left + 1 > best:\n"
        "            best = right - left + 1\n"
        "    return best\n"),
    tests=((((3, 1, 2, 1), 4), 3), (((2, 2, 3), 4), 2),
           (((1, 1, 1), 2), 2), (((5,), 4), 0)),
    search_query="sliding window shrink left pointer subarray sum reset",
)

BUDGET_DAYS = Problem(
    id="budget-streak", title="Longest streak within a spending budget",
    family="sliding_window_shrink",
    statement="Daily costs are positive; return the longest run of "
              "consecutive days costing at most budget in total.",
    naive_code=LONGEST_SUM.naive_code, guarded_code=LONGEST_SUM.guarded_code,
    tests=((((4, 1, 2, 1, 3), 5), 3), (((2, 1, 3, 1, 1), 5), 3),
           (((3, 3, 3), 6), 2)),
    search_query="sliding window shrink left pointer subarray sum reset",
)

SHORTEST = Problem(
    id="shortest-path", title="Shortest path in a weighted graph",
    family="dijkstra_visited_on_push",
    statement="Directed edges (u, v, w) with positive weights; return "
              "the shortest distance from start to target, or -1.",
    naive_code=(
        "def solve(n, edges, start, target):\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v, w in edges:\n"
        "        adj[u].append((v, w))\n"
        "    dist = [-1] * n\n"
        "    dist[start] = 0\n"
        "    queue = [(0, start)]\n"
        "    while queue:\n"
        "        d, u = min(queue)\n"
        "        queue.remove((d, u))\n"
        "        for v, w in adj[u]:\n"
        "            if dist[v] == -1:  # first discovery wins: wrong\n"
        "                dist[v] = d + w\n"
        "                queue.append((dist[v], v))\n"
        "    return dist[target]\n"),
    guarded_code=(
        "def solve(n, edges, start, target):\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v, w in edges:\n"
        "        adj[u].append((v, w))\n"
        "    dist = [-1] * n\n"
        "    dist[start] = 0\n"
        "    queue = [(0, start)]\n"
        "    while queue:\n"
        "        d, u = min(queue)\n"
        "        queue.remove((d, u))\n"
        "        if d > dist[u]:  # stale entry; a shorter path already won\n"
        "            continue\n"
        "        for v, w in adj[u]:\n"
        "            if dist[v] == -1 or d + w < dist[v]:\n"
        "                dist[v] = d + w\n"
        "                queue.append((dist[v], v))\n"
        "    return dist[target]\n"),
    tests=(((3, ((0, 1, 10), (0, 2, 1), (2, 1, 1)), 0, 1), 2),
           ((3, ((0, 1, 4), (1, 2, 4)), 0, 2), 8),
           ((2, ((0, 1, 3),), 1, 0), -1)),
    search_query="dijkstra stale entry visited push shortest path relax",
)

CHEAPEST_ROUTE = Problem(
    id="cheapest-route", title="Cheapest route between cities",
    family="dijkstra_visited_on_push",
    statement="Directed routes (u, v, cost); return the cheapest total "
              "cost from start to target, or -1 if unreachable.",
    naive_code=SHORTEST.naive_code, guarded_code=SHORTEST.guarded_code,
    tests=(((4, ((0, 3, 20), (0, 1, 2), (1, 2, 2), (2, 3, 2)), 0, 3), 6),
           ((4, ((0, 1, 1), (2, 3, 1)), 0, 3), -1)),
    search_query="dijkstra stale entry visited push shortest path relax",
)

TRACK_POS = Problem(
    id="circular-track", title="Position on a circular track",
    family="negative_modulo_wrap",
    statement="A track has n positions 0..n-1. Starting at start, move "
              "delta steps (delta may be negative); return the final "
              "position.",
    naive_code=(
        "def solve(start, delta, n):\n"
        "    x = start + delta\n"
        "    return x - int(x / n) * n  # C-style remainder: can be negative\n"),
    guarded_code=(
        "def solve(start, delta, n):\n"
        "    return (start + delta) % n  # wraps into 0..n-1\n"),
    tests=(((0, -1, 5), 4), ((2, 3, 5), 0), ((1, -3, 5), 3)),
    search_query="negative modulo wrap circular index remainder",
)

CLOCK_HOUR = Problem(
    id="clock-hour", title="Hour after a time shift",
    family="negative_modulo_wrap",
    statement="Given an hour 0..23 and a shift in hours (may be "
              "negative), return the resulting hour 0..23.",
    naive_code=TRACK_POS.naive_code, guarded_code=TRACK_POS.guarded_code,
    tests=(((0, -2, 24), 22), ((23, 2, 24), 1), ((12, -12, 24), 0)),
    search_query="negative modulo wrap circular index remainder",
)

PRICE_TOTAL = Problem(
    id="price-total", title="Do the prices add up to the target?",
    family="float_tolerance_equality",
    statement="Return True iff the prices sum to target (within 1e-9).",
    naive_code=(
        "def solve(prices, target):\n"
        "    total = 0.0\n"
        "    for p in prices:\n"
        "        total += p\n"
        "    return total == target  # 0.1 + 0.2 != 0.3 in binary floats\n"),
    guarded_code=(
        "def solve(prices, target):\n"
        "    total = 0.0\n"
        "    for p in prices:\n"
        "        total += p\n"
        "    return abs(total - target) <= 1e-9  # compare with tolerance\n"),
    tests=((((0.1, 0.2), 0.3), True), (((0.5, 0.5), 1.0), True),
           (((0.1, 0.2), 0.31), False)),
    search_query="float tolerance equality epsilon compare sum",
)

MEASURE_TOTAL = Problem(
    id="measurement-total", title="Do the measurements hit the total?",
    family="float_tolerance_equality",
    statement="Return True iff the measurements sum to target "
              "(within 1e-9).",
    naive_code=PRICE_TOTAL.naive_code, guarded_code=PRICE_TOTAL.guarded_code,
    tests=((((0.7, 0.1, 0.2), 1.0), True), (((1.1, 2.2), 3.3), True),
           (((0.3,), 0.4), False)),
    search_query="float tolerance equality epsilon compare sum",
)


NEXT_GREATER = Problem(
    id="next-greater-element", title="Next greater element for each position",
    family="monotonic_stack_next_greater",
    statement="For each element return the first element to its right "
              "that is strictly greater, or -1.",
    naive_code=(
        "def solve(a):\n"
        "    out = []\n"
        "    for i in range(len(a)):\n"
        "        nxt = a[i + 1] if i + 1 < len(a) and a[i + 1] > a[i] else -1\n"
        "        out.append(nxt)  # only checks the neighbour\n"
        "    return out\n"),
    guarded_code=(
        "def solve(a):\n"
        "    out = [-1] * len(a)\n"
        "    stack = []  # indices with decreasing values, still unresolved\n"
        "    for i in range(len(a)):\n"
        "        while stack and a[stack[-1]] < a[i]:\n"
        "            out[stack.pop()] = a[i]\n"
        "        stack.append(i)\n"
        "    return out\n"),
    tests=((((2, 1, 2, 4, 3),), [4, 2, 4, -1, -1]),
           (((5, 4, 3),), [-1, -1, -1]),
           (((1, 3, 2),), [3, -1, -1])),
    search_query="monotonic stack next greater element unresolved indices",
)

WARMER_DAY = Problem(
    id="warmer-day", title="Next warmer temperature",
    family="monotonic_stack_next_greater",
    statement="For each day return the next strictly warmer temperature "
              "to its right, or -1.",
    naive_code=NEXT_GREATER.naive_code, guarded_code=NEXT_GREATER.guarded_code,
    tests=((((73, 74, 75, 71, 69, 72),), [74, 75, -1, 72, 72, -1]),
           (((30, 30, 31),), [31, 31, -1])),
    search_query="monotonic stack next greater element unresolved indices",
)

KTH_LARGEST = Problem(
    id="kth-largest", title="K-th largest element (1-indexed k)",
    family="heap_kth_index",
    statement="Return the k-th largest value; k is 1-indexed, so k=1 "
              "is the maximum. Duplicates count separately.",
    naive_code=(
        "def solve(a, k):\n"
        "    ranked = sorted(a, reverse=True)\n"
        "    return ranked[k] if k < len(ranked) else ranked[-1]  # 0-indexed slip\n"),
    guarded_code=(
        "def solve(a, k):\n"
        "    return sorted(a, reverse=True)[k - 1]  # k is 1-indexed\n"),
    tests=((((3, 2, 1, 5, 6, 4), 2), 5), (((7,), 1), 7),
           (((3, 3, 3), 3), 3)),
    search_query="kth largest one indexed k minus one heap top k",
)

KTH_SCORE = Problem(
    id="kth-highest-score", title="K-th highest score",
    family="heap_kth_index",
    statement="Return the k-th highest score; k=1 is the top score.",
    naive_code=KTH_LARGEST.naive_code, guarded_code=KTH_LARGEST.guarded_code,
    tests=((((90, 80, 100), 1), 100), (((50, 50, 40), 2), 50)),
    search_query="kth largest one indexed k minus one heap top k",
)

ANAGRAM = Problem(
    id="anagram-check", title="Are two strings anagrams?",
    family="anagram_frequency_counts",
    statement="Return True iff the strings use exactly the same "
              "letters with the same multiplicities.",
    naive_code=(
        "def solve(s, t):\n"
        "    return set(s) == set(t)  # ignores letter counts\n"),
    guarded_code=(
        "def solve(s, t):\n"
        "    if len(s) != len(t):\n"
        "        return False\n"
        "    counts = {}\n"
        "    for ch in s:\n"
        "        counts[ch] = counts.get(ch, 0) + 1\n"
        "    for ch in t:\n"
        "        counts[ch] = counts.get(ch, 0) - 1\n"
        "        if counts[ch] < 0:\n"
        "            return False\n"
        "    return True\n"),
    tests=((("aab", "abb"), False), (("listen", "silent"), True),
           (("abc", "ab"), False)),
    search_query="anagram frequency counts multiplicity set equality",
)

PERMUTATION = Problem(
    id="permutation-check", title="Is one string a permutation of another?",
    family="anagram_frequency_counts",
    statement="Return True iff t is a permutation of s.",
    naive_code=ANAGRAM.naive_code, guarded_code=ANAGRAM.guarded_code,
    tests=((("aacc", "ccaa"), True), (("aacc", "accc"), False)),
    search_query="anagram frequency counts multiplicity set equality",
)

GRID_NEIGHBORS = Problem(
    id="grid-neighbors", title="In-bounds neighbours of a grid cell",
    family="grid_boundary_neighbors",
    statement="Grid has rows x cols cells. Return the sorted list of "
              "4-directionally adjacent in-bounds cells of (r, c) as "
              "[r, c] pairs.",
    naive_code=(
        "def solve(rows, cols, r, c):\n"
        "    out = []\n"
        "    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):\n"
        "        nr, nc = r + dr, c + dc\n"
        "        if nr < rows and nc < cols:  # negative index wraps\n"
        "            out.append([nr, nc])\n"
        "    return sorted(out)\n"),
    guarded_code=(
        "def solve(rows, cols, r, c):\n"
        "    out = []\n"
        "    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):\n"
        "        nr, nc = r + dr, c + dc\n"
        "        if 0 <= nr < rows and 0 <= nc < cols:\n"
        "            out.append([nr, nc])\n"
        "    return sorted(out)\n"),
    tests=(((3, 3, 0, 0), [[0, 1], [1, 0]]),
           ((3, 3, 1, 1), [[0, 1], [1, 0], [1, 2], [2, 1]]),
           ((1, 1, 0, 0), [])),
    search_query="grid boundary neighbors negative index bounds check",
)

ISLAND_MOVES = Problem(
    id="island-moves", title="Legal moves on a board",
    family="grid_boundary_neighbors",
    statement="Board has rows x cols squares; return sorted legal "
              "4-directional moves from (r, c) as [r, c] pairs.",
    naive_code=GRID_NEIGHBORS.naive_code,
    guarded_code=GRID_NEIGHBORS.guarded_code,
    tests=(((2, 4, 0, 3), [[0, 2], [1, 3]]),
           ((4, 4, 3, 0), [[2, 0], [3, 1]])),
    search_query="grid boundary neighbors negative index bounds check",
)


COMPONENTS = Problem(
    id="count-components", title="Count connected components (DSU)",
    family="dsu_root_finding",
    statement="n nodes 0..n-1, union edges given; return number of "
              "connected components.",
    naive_code=(
        "def solve(n, edges):\n"
        "    parent = list(range(n))\n"
        "    for a, b in edges:\n"
        "        parent[b] = a  # attach without finding roots\n"
        "    return len(set(parent))  # counts parents, not roots\n"),
    guarded_code=(
        "def solve(n, edges):\n"
        "    parent = list(range(n))\n"
        "    def find(x):\n"
        "        while parent[x] != x:\n"
        "            parent[x] = parent[parent[x]]\n"
        "            x = parent[x]\n"
        "        return x\n"
        "    for a, b in edges:\n"
        "        ra, rb = find(a), find(b)\n"
        "        if ra != rb:\n"
        "            parent[rb] = ra\n"
        "    return len({find(i) for i in range(n)})\n"),
    tests=(((4, ((0, 1), (1, 2), (2, 3))), 1),
           ((5, ((0, 1), (2, 3))), 3),
           ((3, ()), 3)),
    search_query="disjoint set union find root path compression components",
)

TEAMS = Problem(
    id="count-teams", title="How many teams after merges?",
    family="dsu_root_finding",
    statement="n players, merge pairs given; return number of teams.",
    naive_code=COMPONENTS.naive_code, guarded_code=COMPONENTS.guarded_code,
    tests=(((6, ((0, 1), (1, 2), (3, 4), (4, 5), (2, 3))), 1),
           ((4, ((0, 3),)), 3)),
    search_query="disjoint set union find root path compression components",
)

XOR_RANGE = Problem(
    id="xor-range", title="XOR of subarray a[l..r]",
    family="xor_prefix_range",
    statement="Return a[l] ^ a[l+1] ^ ... ^ a[r] inclusive.",
    naive_code=(
        "def solve(a, l, r):\n"
        "    pref = [0]\n"
        "    for v in a:\n"
        "        pref.append(pref[-1] ^ v)\n"
        "    return pref[r] ^ pref[l]  # drops a[r], keeps a[l-1] logic\n"),
    guarded_code=(
        "def solve(a, l, r):\n"
        "    pref = [0]\n"
        "    for v in a:\n"
        "        pref.append(pref[-1] ^ v)\n"
        "    return pref[r + 1] ^ pref[l]  # pref[i] = xor of a[:i]\n"),
    tests=((((1, 2, 3, 4), 0, 3), 4), (((5, 1, 5), 0, 2), 1),
           (((7, 7, 7), 1, 1), 7)),
    search_query="prefix xor subarray range pref r plus one",
)

XOR_SEGMENT = Problem(
    id="xor-segment", title="XOR of a segment",
    family="xor_prefix_range",
    statement="Return xor of a[l..r] inclusive.",
    naive_code=XOR_RANGE.naive_code, guarded_code=XOR_RANGE.guarded_code,
    tests=((((2, 4, 8), 0, 2), 14), (((9, 9), 0, 0), 9)),
    search_query="prefix xor subarray range pref r plus one",
)

LEADERBOARD = Problem(
    id="leaderboard", title="Leaderboard order",
    family="sort_tiebreak_order",
    statement="Entries are (name, score). Sort by score descending; "
              "ties break by name ascending. Return names.",
    naive_code=(
        "def solve(entries):\n"
        "    ranked = sorted(entries, key=lambda e: -e[1])\n"
        "    return [name for name, _ in ranked]  # ties keep input order\n"),
    guarded_code=(
        "def solve(entries):\n"
        "    ranked = sorted(entries, key=lambda e: (-e[1], e[0]))\n"
        "    return [name for name, _ in ranked]\n"),
    tests=((((('bob', 10), ('amy', 10), ('cy', 7)),), ['amy', 'bob', 'cy']), (((('zoe', 5), ('al', 9)),), ['al', 'zoe'])),
    search_query="sort tie break secondary key score descending name ascending",
)

RANKING = Problem(
    id="contest-ranking", title="Contest ranking with ties",
    family="sort_tiebreak_order",
    statement="Sort (name, points) by points descending, name ascending "
              "on ties; return names.",
    naive_code=LEADERBOARD.naive_code, guarded_code=LEADERBOARD.guarded_code,
    tests=((((('kim', 3), ('lee', 3), ('ada', 3)),), ['ada', 'kim', 'lee']),),
    search_query="sort tie break secondary key score descending name ascending",
)

FLOOR_DIV = Problem(
    id="floor-div", title="Floor division with negatives",
    family="floor_division_negative",
    statement="Return floor(a / b) for integers, b > 0; a may be "
              "negative. Floor rounds toward negative infinity.",
    naive_code=(
        "def solve(a, b):\n"
        "    return int(a / b)  # truncates toward zero, C++ style\n"),
    guarded_code=(
        "def solve(a, b):\n"
        "    return a // b  # Python // is true floor division\n"),
    tests=(((7, 2), 3), ((-7, 2), -4), ((-6, 3), -2), ((0, 5), 0)),
    search_query="floor division negative truncates toward zero int",
)

BUCKETS = Problem(
    id="bucket-index", title="Bucket index for signed values",
    family="floor_division_negative",
    statement="Values are bucketed by floor(v / width), width > 0; "
              "v may be negative. Return the bucket index.",
    naive_code=FLOOR_DIV.naive_code, guarded_code=FLOOR_DIV.guarded_code,
    tests=(((-1, 4), -1), ((9, 4), 2), ((-9, 4), -3)),
    search_query="floor division negative truncates toward zero int",
)

# family -> (training problem that teaches the lesson, transfer problem)
FAMILIES = {
    "inclusive_endpoints": (MERGE, INSERT),
    "binary_search_boundary": (LOWER_BOUND, FIRST_DAY),
    "prefix_sum_off_by_one": (RANGE_SUM, SLICE_TOTAL),
    "dp_base_case": (CLIMB, TILING),
    "knapsack_item_reuse": (KNAPSACK, BUDGET),
    "greedy_sort_by_end": (ACTIVITIES, MEETINGS),
    "bfs_visited_on_enqueue": (REACHABLE, TOWNS),
    "two_sum_self_pairing": (TWO_SUM, PRICE_PAIR),
    "sliding_window_shrink": (LONGEST_SUM, BUDGET_DAYS),
    "dijkstra_visited_on_push": (SHORTEST, CHEAPEST_ROUTE),
    "negative_modulo_wrap": (TRACK_POS, CLOCK_HOUR),
    "float_tolerance_equality": (PRICE_TOTAL, MEASURE_TOTAL),
    "monotonic_stack_next_greater": (NEXT_GREATER, WARMER_DAY),
    "heap_kth_index": (KTH_LARGEST, KTH_SCORE),
    "anagram_frequency_counts": (ANAGRAM, PERMUTATION),
    "grid_boundary_neighbors": (GRID_NEIGHBORS, ISLAND_MOVES),
    "dsu_root_finding": (COMPONENTS, TEAMS),
    "xor_prefix_range": (XOR_RANGE, XOR_SEGMENT),
    "sort_tiebreak_order": (LEADERBOARD, RANKING),
    "floor_division_negative": (FLOOR_DIV, BUCKETS),
}
ALL_PROBLEMS = tuple(p for pair in FAMILIES.values() for p in pair)

LESSONS = {
    "inclusive_endpoints": (
        "Inclusive interval endpoints: intervals that touch at an endpoint "
        "overlap, so the merge test must be start <= last_end, not <. "
        "Always add a touching-endpoint test case before submitting."),
    "binary_search_boundary": (
        "Binary search boundary: returning any equal mid is wrong when "
        "duplicates exist. Use half-open [lo, hi), move hi=mid on "
        "a[mid] >= x, and test duplicates plus x above all elements."),
    "prefix_sum_off_by_one": (
        "Prefix sum off by one: pref[i] sums a[:i], so inclusive "
        "a[l..r] is pref[r+1]-pref[l]. Always test l=0 and l=r."),
    "dp_base_case": (
        "DP base case: the empty state usually counts as one way "
        "(dp[0]=1); forgetting it corrupts every later state. "
        "Always test n=0 and n=2."),
    "knapsack_item_reuse": (
        "0/1 knapsack item reuse: forward capacity iteration reuses "
        "the same item unlimited times. Iterate capacity in reverse "
        "for 0/1; forward is only for unbounded knapsack."),
    "greedy_sort_by_end": (
        "Greedy activity selection: sort by finish/end time, not start "
        "time; an early-starting long activity blocks everything after "
        "it. Always test one long activity against two short ones."),
    "bfs_visited_on_enqueue": (
        "BFS visited timing: mark nodes visited when they are enqueued, "
        "not when dequeued, or the same node enters the queue through "
        "two parents and gets counted twice. Test a diamond graph."),
    "two_sum_self_pairing": (
        "Two-sum self pairing: check the complement before inserting "
        "the current element, so an element never pairs with itself "
        "when target == 2*v. Test a single half-target element and a "
        "duplicated half-target pair."),
    "sliding_window_shrink": (
        "Sliding window shrink: when the window breaks the constraint, "
        "shrink from the left while it is violated instead of resetting "
        "the window; resetting throws away a still-valid suffix. "
        "Test an optimum that starts inside the previous window."),
    "dijkstra_visited_on_push": (
        "Dijkstra stale entries: first discovery is not the shortest "
        "path. Relax whenever a shorter distance appears and skip "
        "stale queue entries whose distance exceeds the recorded best. "
        "Test a long direct edge against a short two-hop path."),
    "negative_modulo_wrap": (
        "Negative modulo wrap: C-style remainder keeps the sign of the "
        "dividend, so circular indices can go negative. Wrap with a "
        "true modulo into 0..n-1 and test moving backwards past zero."),
    "float_tolerance_equality": (
        "Float tolerance equality: binary floats make 0.1+0.2 != 0.3, "
        "so never compare computed floats with ==. Compare "
        "abs(a-b) <= 1e-9 and test tenths that should sum exactly."),
    "monotonic_stack_next_greater": (
        "Monotonic stack next greater: the answer is the first greater "
        "element anywhere to the right, not the immediate neighbour. "
        "Keep unresolved indices on a decreasing stack and resolve "
        "them when a larger value arrives; test equal values (not "
        "strictly greater) and a late spike."),
    "heap_kth_index": (
        "K-th largest indexing: k is 1-indexed in the statement, so "
        "the answer is sorted_desc[k-1], and a size-k heap's top is "
        "the k-th largest. Test k=1 (the maximum) and k=len(a)."),
    "anagram_frequency_counts": (
        "Anagram frequency counts: equal letter sets are not anagrams; "
        "multiplicities must match. Count frequencies (or sort) and "
        "test aab vs abb, where the sets match but counts do not."),
    "grid_boundary_neighbors": (
        "Grid boundary neighbours: check both bounds, 0 <= nr < rows "
        "and 0 <= nc < cols. Checking only the upper bound lets "
        "negative indices wrap to the opposite edge. Test all four "
        "corners and a 1x1 grid."),
    "dsu_root_finding": (
        "DSU root finding: parent pointers form trees, so counting "
        "distinct parents overcounts components. Always find(x) with "
        "path compression before comparing or counting, and union "
        "roots, not nodes. Test a chain 0-1-2-3 (one component)."),
    "xor_prefix_range": (
        "Prefix xor range: pref[i] is the xor of a[:i], so xor of "
        "a[l..r] inclusive is pref[r+1] ^ pref[l]. Using pref[r] drops "
        "a[r]. Test l=0, l=r, and a full-range query."),
    "sort_tiebreak_order": (
        "Sort tie-break order: a stable sort by score alone keeps "
        "input order on ties, which the statement rarely wants. Put "
        "every tie-break in the key, e.g. (-score, name). Test equal "
        "scores given in reverse name order."),
    "floor_division_negative": (
        "Floor division with negatives: int(a/b) truncates toward "
        "zero (C++ semantics), so int(-7/2) is -3, not floor -4. "
        "Use a // b for true floor. Test a negative non-multiple "
        "and a negative exact multiple."),
}

# Per-family knowledgebase checklists: uploaded to Meko as one combined
# document (KB_CHECKLISTS.md) and seeded locally via KB_DOCS below.
KB_CHECKLISTS = {
    "inclusive_endpoints": (
        "Sort by start. Decide inclusive vs half-open endpoints from the "
        "statement before coding; touching inclusive intervals merge "
        "(start <= last_end). Test: empty input, single interval, "
        "touching endpoints, one interval fully inside another."),
    "binary_search_boundary": (
        "State the invariant and interval convention first; prefer "
        "half-open [lo, hi) with hi=mid on a[mid] >= x. Never return an "
        "arbitrary equal mid when duplicates exist. Test: duplicates, "
        "x below all, x above all, empty array."),
    "prefix_sum_off_by_one": (
        "Write down what pref[i] means (pref[i] sums a[:i]) before using "
        "it; inclusive a[l..r] is pref[r+1]-pref[l]. Test: l=0, l=r, "
        "full range."),
    "dp_base_case": (
        "Enumerate n=0,1,2 by hand before coding the recurrence; the "
        "empty state usually counts as one way (dp[0]=1) and seeds later "
        "states. Test n=0 explicitly."),
    "knapsack_item_reuse": (
        "Decide 0/1 vs unbounded before choosing loop direction: reverse "
        "capacity iteration for 0/1 (each item once), forward only for "
        "unbounded. Test one item with capacity for several copies."),
    "greedy_sort_by_end": (
        "For activity/meeting selection sort by finish (end) time, then "
        "take every activity starting at or after the last taken end. "
        "Sorting by start lets one long activity block many short ones. "
        "Test: one long activity vs two short ones, touching activities."),
    "bfs_visited_on_enqueue": (
        "Mark a node visited (or set its distance) when enqueueing it, "
        "not when dequeueing; otherwise two parents enqueue the same "
        "node and it is processed/counted twice. Test: diamond graph, "
        "triangle, k=0."),
    "two_sum_self_pairing": (
        "One pass: check whether target-v was already seen, then insert "
        "v. Preloading the whole array lets an element pair with itself "
        "when target == 2*v. Test: single half-target element (False), "
        "duplicated half-target pair (True)."),
    "sliding_window_shrink": (
        "Expand right, then shrink left while the constraint is "
        "violated; never reset the window to the current element, "
        "because the optimal window may start inside the old one. "
        "Test: optimum crossing the reset point, single element "
        "already over budget, all-equal values."),
    "dijkstra_visited_on_push": (
        "Push every improved distance; on pop, skip stale entries "
        "(popped distance greater than recorded best). Marking visited "
        "at first discovery freezes a possibly long path. Test: long "
        "direct edge vs short detour, unreachable target."),
    "negative_modulo_wrap": (
        "Decide the target range first (0..n-1) and use a true modulo "
        "wrap; sign-preserving remainder returns negative indices for "
        "backwards moves. Test: step back past zero, full laps, "
        "negative delta larger than n."),
    "float_tolerance_equality": (
        "Never test computed floats with ==; use abs(a-b) <= eps with "
        "eps stated in the problem (1e-9 here). Test: tenths summing "
        "to a round number, a near-miss just outside eps."),
    "monotonic_stack_next_greater": (
        "Scan left to right with a stack of unresolved indices whose "
        "values are decreasing; a new larger value resolves every "
        "smaller index on top. Equal values do not resolve (strictly "
        "greater). Test: decreasing array, duplicates, late spike."),
    "heap_kth_index": (
        "Confirm whether k is 1-indexed before coding; k=1 must return "
        "the maximum. With a min-heap keep exactly k elements, its top "
        "is the answer. Test k=1, k=n, duplicates counting separately."),
    "anagram_frequency_counts": (
        "Compare frequency maps, not sets: increment for s, decrement "
        "for t, fail on any negative count; lengths must match first. "
        "Test: aab vs abb, different lengths, empty strings."),
    "grid_boundary_neighbors": (
        "For each of the 4 directions check 0 <= nr < rows and "
        "0 <= nc < cols before accepting; negative indices silently "
        "wrap in Python. Test: four corners, edges, 1x1 grid."),
    "dsu_root_finding": (
        "Implement find with path compression and union by attaching "
        "roots; never compare or count raw parent pointers. Components "
        "are distinct roots. Test: chain unions, no edges, self-loop."),
    "xor_prefix_range": (
        "Define pref[i] = xor of a[:i] (pref[0]=0); range xor l..r is "
        "pref[r+1]^pref[l] because xor is its own inverse. Test l=0, "
        "l=r, values that cancel in pairs."),
    "sort_tiebreak_order": (
        "Read the tie rule from the statement and encode all keys in "
        "one tuple, negating numeric keys for descending order; do not "
        "rely on sort stability/input order. Test ties in adversarial "
        "input order."),
    "floor_division_negative": (
        "Decide floor vs truncation from the statement: Python // "
        "floors, int(a/b) truncates toward zero and also loses "
        "precision on big ints. Test negative non-multiples and "
        "exact multiples."),
}

KB_DOCS = [
    ("Interval problems checklist",
     "Sort by start. Decide inclusive vs half-open endpoints from the "
     "statement before coding. Test: empty input, single interval, "
     "touching endpoints, one interval fully inside another."),
    ("Boundary checklist",
     "Binary search: state the invariant and interval convention first. "
     "Prefix sums: write what pref[i] means. DP: enumerate n=0,1,2 by "
     "hand. Knapsack: decide 0/1 vs unbounded before choosing loop "
     "direction."),
    ("Upsolve routine",
     "After a contest, re-solve every problem you failed within 48 hours, "
     "write the root-cause tag in one sentence, and queue two problems "
     "with the same tag for the next week."),
] + [(f"Checklist: {family}", body)
     for family, body in KB_CHECKLISTS.items()]


def run_tests(problem: Problem, code: str) -> list[dict]:
    """Execute candidate code against the problem's tests."""
    namespace: dict = {}
    import builtins as _b
    safe = {k: getattr(_b, k) for k in
            ("sorted max min len range list abs sum enumerate int float "
             "set dict tuple zip map filter reversed all any pow divmod "
             "round str bool chr ord isinstance").split()}
    safe.update({"True": True, "False": False, "None": None,
                 "__import__": __import__})
    try:
        exec(code, {"__builtins__": safe}, namespace)
        solve = namespace["solve"]
    except Exception as e:  # model code may not even define solve
        return [{"args": a, "expected": x, "got": f"error: {e}",
                 "passed": False} for a, x in problem.tests]
    results = []
    for args, expected in problem.tests:
        # Deep-copy list/tuple args so a mutating solution can't corrupt tests.
        copied = tuple([list(x) if isinstance(x, tuple) else x for x in a]
                       if isinstance(a, tuple) else a for a in args)
        try:
            got = solve(*copied)
        except Exception as e:
            got = f"error: {e}"
        results.append({"args": args, "expected": expected, "got": got,
                        "passed": got == expected})
    return results
