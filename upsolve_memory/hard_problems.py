"""Hard composite transfer problems (added 2026-12-23).

Motivation: the 20 seed transfer problems are too easy to measure a
memory delta with a real model (Nemotron 5/5 vs 5/5; LFM3-1.7B
17/20 vs 17/20). Each problem here embeds one family's pitfall inside
a composite, disguised task with several interacting steps, so the
recalled lesson is necessary but not sufficient. Statements do not
hint at the pitfall. `naive_code` is the same solution with only the
family pitfall reintroduced; tests must fail it and pass
`guarded_code` (checked in tests/test_hard_problems.py).
"""
from __future__ import annotations

from .problems import Problem

HARD_BFS = Problem(
    id="hard-flood-fill-reach",
    title="Cells reachable by flood water",
    family="bfs_visited_on_enqueue",
    statement=(
        "A grid is given as a tuple of strings: 'S' is a water source "
        "(there may be several), '#' is a wall, '.' is open floor. "
        "Water spreads to 4-neighbours, one step per hour, starting "
        "from all sources at hour 0. Return how many distinct cells "
        "(including sources) the water reaches within k hours."),
    naive_code=(
        "def solve(grid, k):\n"
        "    rows, cols = len(grid), len(grid[0])\n"
        "    q = [(r, c, 0) for r in range(rows) for c in range(cols)\n"
        "         if grid[r][c] == 'S']\n"
        "    seen = set(); count = len(q)\n"
        "    while q:\n"
        "        r, c, d = q.pop(0)\n"
        "        if (r, c) in seen or d == k:\n"
        "            continue\n"
        "        seen.add((r, c))  # marked on dequeue, too late\n"
        "        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n"
        "            nr, nc = r+dr, c+dc\n"
        "            if 0 <= nr < rows and 0 <= nc < cols \\\n"
        "               and grid[nr][nc] != '#' and (nr, nc) not in seen:\n"
        "                count += 1\n"
        "                q.append((nr, nc, d+1))\n"
        "    return count\n"),
    guarded_code=(
        "def solve(grid, k):\n"
        "    rows, cols = len(grid), len(grid[0])\n"
        "    seen = {(r, c) for r in range(rows) for c in range(cols)\n"
        "            if grid[r][c] == 'S'}\n"
        "    q = [(r, c, 0) for (r, c) in seen]\n"
        "    while q:\n"
        "        r, c, d = q.pop(0)\n"
        "        if d == k:\n"
        "            continue\n"
        "        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n"
        "            nr, nc = r+dr, c+dc\n"
        "            if 0 <= nr < rows and 0 <= nc < cols \\\n"
        "               and grid[nr][nc] != '#' and (nr, nc) not in seen:\n"
        "                seen.add((nr, nc))  # mark on enqueue\n"
        "                q.append((nr, nc, d+1))\n"
        "    return len(seen)\n"),
    tests=(
        ((("S..", "...", "..#"), 2), 6),
        ((("S#S", "..."), 1), 4),
        ((("S..", "###", "..S"), 10), 6),
        ((("S",), 0), 1),
        ((("S...", "...."), 3), 7),
    ),
    search_query="bfs visited on enqueue diamond graph counted twice",
)

HARD_DIJKSTRA = Problem(
    id="hard-coupon-route",
    title="Cheapest route with one half-price coupon",
    family="dijkstra_visited_on_push",
    statement=(
        "Cities 0..n-1 are connected by undirected roads; edges is a "
        "tuple of (u, v, w) with even positive w. You hold one coupon "
        "that halves the price of a single road you traverse (you may "
        "also not use it). Return the cheapest total price from s to "
        "t, or -1 if unreachable."),
    naive_code=(
        "def solve(n, edges, s, t):\n"
        "    import heapq\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v, w in edges:\n"
        "        adj[u].append((v, w)); adj[v].append((u, w))\n"
        "    dist = {(s, 0): 0}; seen = {(s, 0)}\n"
        "    pq = [(0, s, 0)]\n"
        "    while pq:\n"
        "        d, u, used = heapq.heappop(pq)\n"
        "        for v, w in adj[u]:\n"
        "            for nd, nu in ((d + w, used),\n"
        "                           (d + w // 2, 1) if not used else (None, None)):\n"
        "                if nd is None or (v, nu) in seen:\n"
        "                    continue  # first discovery wins (wrong)\n"
        "                seen.add((v, nu)); dist[(v, nu)] = nd\n"
        "                heapq.heappush(pq, (nd, v, nu))\n"
        "    ans = [dist[k] for k in dist if k[0] == t]\n"
        "    return min(ans) if ans else -1\n"),
    guarded_code=(
        "def solve(n, edges, s, t):\n"
        "    import heapq\n"
        "    adj = [[] for _ in range(n)]\n"
        "    for u, v, w in edges:\n"
        "        adj[u].append((v, w)); adj[v].append((u, w))\n"
        "    dist = {(s, 0): 0}\n"
        "    pq = [(0, s, 0)]\n"
        "    while pq:\n"
        "        d, u, used = heapq.heappop(pq)\n"
        "        if d > dist.get((u, used), 10**18):\n"
        "            continue  # stale entry\n"
        "        for v, w in adj[u]:\n"
        "            for nd, nu in ((d + w, used),\n"
        "                           (d + w // 2, 1) if not used else (None, None)):\n"
        "                if nd is None:\n"
        "                    continue\n"
        "                if nd < dist.get((v, nu), 10**18):\n"
        "                    dist[(v, nu)] = nd\n"
        "                    heapq.heappush(pq, (nd, v, nu))\n"
        "    ans = [dist[k] for k in dist if k[0] == t]\n"
        "    return min(ans) if ans else -1\n"),
    tests=(
        ((4, ((0, 1, 10), (1, 3, 10), (0, 2, 2), (2, 3, 2)), 0, 3), 3),
        ((3, ((0, 1, 8), (1, 2, 8), (0, 2, 30)), 0, 2), 12),
        ((2, (), 0, 1), -1),
        ((5, ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 4, 4), (0, 4, 100)), 0, 4), 14),
        ((3, ((0, 1, 6), (0, 2, 10), (2, 1, 2)), 0, 1), 3),
    ),
    search_query="dijkstra stale entries first discovery not shortest",
)

HARD_DP = Problem(
    id="hard-broken-stairs",
    title="Climbing stairs with broken steps",
    family="dp_base_case",
    statement=(
        "You climb from the ground (step 0) to step n, moving up 1 or "
        "2 steps at a time. Steps listed in the tuple `broken` cannot "
        "be landed on (step 0 and step n are never broken). Return "
        "the number of distinct routes. Being already at the top "
        "(n = 0) counts as one route."),
    naive_code=(
        "def solve(n, broken):\n"
        "    bad = set(broken)\n"
        "    dp = [0] * (n + 1)\n"
        "    if n >= 1:\n"
        "        dp[1] = 0 if 1 in bad else 1\n"
        "    for i in range(2, n + 1):\n"
        "        if i not in bad:\n"
        "            dp[i] = dp[i-1] + dp[i-2]\n"
        "    return dp[n]\n"),
    guarded_code=(
        "def solve(n, broken):\n"
        "    bad = set(broken)\n"
        "    dp = [0] * (n + 1)\n"
        "    dp[0] = 1  # empty route counts\n"
        "    for i in range(1, n + 1):\n"
        "        if i in bad:\n"
        "            continue\n"
        "        dp[i] = dp[i-1] + (dp[i-2] if i >= 2 else 0)\n"
        "    return dp[n]\n"),
    tests=(
        ((0, ()), 1),
        ((5, ()), 8),
        ((5, (3,)), 2),
        ((6, (2, 4)), 1),
        ((10, (5,)), 25),
    ),
    search_query="dp base case empty state dp[0]=1",
)

HARD_DSU = Problem(
    id="hard-teams-largest",
    title="Teams after merges: count and largest size",
    family="dsu_root_finding",
    statement=(
        "There are n people numbered 0..n-1. Each pair (a, b) in "
        "`merges` puts a and b on the same team (transitively). "
        "Return a tuple (number_of_teams, size_of_largest_team)."),
    naive_code=(
        "def solve(n, merges):\n"
        "    parent = list(range(n))\n"
        "    for a, b in merges:\n"
        "        parent[b] = a\n"
        "    counts = {}\n"
        "    for x in range(n):\n"
        "        counts[parent[x]] = counts.get(parent[x], 0) + 1\n"
        "    return (len(counts), max(counts.values()) if counts else 0)\n"),
    guarded_code=(
        "def solve(n, merges):\n"
        "    parent = list(range(n))\n"
        "    def find(x):\n"
        "        while parent[x] != x:\n"
        "            parent[x] = parent[parent[x]]\n"
        "            x = parent[x]\n"
        "        return x\n"
        "    for a, b in merges:\n"
        "        ra, rb = find(a), find(b)\n"
        "        if ra != rb:\n"
        "            parent[rb] = ra\n"
        "    counts = {}\n"
        "    for x in range(n):\n"
        "        r = find(x)\n"
        "        counts[r] = counts.get(r, 0) + 1\n"
        "    return (len(counts), max(counts.values()) if counts else 0)\n"),
    tests=(
        ((5, ((0, 1), (1, 2), (2, 3))), (2, 4)),
        ((4, ()), (4, 1)),
        ((6, ((0, 1), (2, 3), (4, 5), (1, 3))), (2, 4)),
        ((3, ((0, 1), (0, 1), (1, 2))), (1, 3)),
        ((7, ((6, 5), (5, 4), (4, 3), (3, 2), (2, 1), (1, 0))), (1, 7)),
    ),
    search_query="dsu root finding find path compression count parents",
)

HARD_KNAPSACK = Problem(
    id="hard-limited-picks",
    title="Best value with capacity and pick limit",
    family="knapsack_item_reuse",
    statement=(
        "Items is a tuple of (weight, value). Choose a subset of at "
        "most m items with total weight at most cap maximising total "
        "value. Each item may be taken at most once. Return the best "
        "total value."),
    naive_code=(
        "def solve(items, cap, m):\n"
        "    dp = [[0] * (cap + 1) for _ in range(m + 1)]\n"
        "    for w, v in items:\n"
        "        for k in range(1, m + 1):\n"
        "            for c in range(w, cap + 1):\n"
        "                dp[k][c] = max(dp[k][c], dp[k-1][c-w] + v)\n"
        "    return dp[m][cap]\n"),
    guarded_code=(
        "def solve(items, cap, m):\n"
        "    dp = [[0] * (cap + 1) for _ in range(m + 1)]\n"
        "    for w, v in items:\n"
        "        for k in range(m, 0, -1):  # reverse: item used once\n"
        "            for c in range(cap, w - 1, -1):\n"
        "                dp[k][c] = max(dp[k][c], dp[k-1][c-w] + v)\n"
        "    return dp[m][cap]\n"),
    tests=(
        ((((2, 3), (3, 4), (4, 5)), 5, 2), 7),
        ((((1, 10),), 5, 3), 10),
        ((((3, 5), (3, 5), (3, 5)), 9, 2), 10),
        ((((5, 9), (4, 7), (4, 7)), 8, 2), 14),
        ((((2, 2), (2, 3)), 2, 1), 3),
    ),
    search_query="0/1 knapsack reverse capacity iteration item reuse",
)

HARD_SLIDING = Problem(
    id="hard-flip-zeros",
    title="Longest streak after flipping zeros",
    family="sliding_window_shrink",
    statement=(
        "Given a tuple of 0s and 1s and an integer k, you may flip at "
        "most k zeros to ones. Return the length of the longest "
        "contiguous segment that can be made all ones this way."),
    naive_code=(
        "def solve(a, k):\n"
        "    best = cur = zeros = 0\n"
        "    for x in a:\n"
        "        if x == 0:\n"
        "            zeros += 1\n"
        "        if zeros > k:\n"
        "            cur = 0; zeros = 0\n"
        "            continue\n"
        "        cur += 1\n"
        "        best = max(best, cur)\n"
        "    return best\n"),
    guarded_code=(
        "def solve(a, k):\n"
        "    best = left = zeros = 0\n"
        "    for right, x in enumerate(a):\n"
        "        if x == 0:\n"
        "            zeros += 1\n"
        "        while zeros > k:  # shrink, never reset\n"
        "            if a[left] == 0:\n"
        "                zeros -= 1\n"
        "            left += 1\n"
        "        best = max(best, right - left + 1)\n"
        "    return best\n"),
    tests=(
        (((1, 1, 0, 1, 1, 1, 0, 1), 1), 6),
        (((0, 0, 1), 1), 2),
        (((1, 0, 1, 0, 1), 2), 5),
        (((0, 1, 1, 0, 0, 1, 1, 1), 2), 7),
        (((0, 0, 0), 0), 0),
    ),
    search_query="sliding window shrink left while violated not reset",
)

HARD_BINARY = Problem(
    id="hard-ship-capacity",
    title="Minimum ship capacity",
    family="binary_search_boundary",
    statement=(
        "Packages with weights in tuple `weights` must be shipped in "
        "order within `days` days. Each day the ship carries a "
        "contiguous batch whose total weight is at most its capacity. "
        "Return the minimum integer capacity that makes this "
        "possible."),
    naive_code=(
        "def solve(weights, days):\n"
        "    def ok(cap):\n"
        "        used, load = 1, 0\n"
        "        for w in weights:\n"
        "            if load + w > cap:\n"
        "                used += 1; load = 0\n"
        "            load += w\n"
        "        return used <= days\n"
        "    lo, hi = max(weights), sum(weights)\n"
        "    while lo <= hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if ok(mid):\n"
        "            return mid\n"
        "        lo = mid + 1\n"
        "    return lo\n"),
    guarded_code=(
        "def solve(weights, days):\n"
        "    def ok(cap):\n"
        "        used, load = 1, 0\n"
        "        for w in weights:\n"
        "            if load + w > cap:\n"
        "                used += 1; load = 0\n"
        "            load += w\n"
        "        return used <= days\n"
        "    lo, hi = max(weights), sum(weights)  # answer in [lo, hi]\n"
        "    while lo < hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if ok(mid):\n"
        "            hi = mid\n"
        "        else:\n"
        "            lo = mid + 1\n"
        "    return lo\n"),
    tests=(
        (((1, 2, 3, 4, 5, 6, 7, 8, 9, 10), 5), 15),
        (((3, 2, 2, 4, 1, 4), 3), 6),
        (((5,), 1), 5),
        (((2, 2, 2, 2), 2), 4),
        (((10, 1, 1, 1), 2), 10),
    ),
    search_query="binary search boundary half-open invariant duplicates",
)

HARD_INCLUSIVE = Problem(
    id="hard-covered-points",
    title="Integer points covered by bookings",
    family="inclusive_endpoints",
    statement=(
        "Bookings is a tuple of (start, end) day ranges, both ends "
        "inclusive. Return how many distinct integer days are covered "
        "by at least one booking. Bookings may be unsorted and may "
        "overlap or touch."),
    naive_code=(
        "def solve(bookings):\n"
        "    out = []\n"
        "    for s, e in sorted(bookings):\n"
        "        if out and s < out[-1][1]:\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return sum(e - s for s, e in out)\n"),
    guarded_code=(
        "def solve(bookings):\n"
        "    out = []\n"
        "    for s, e in sorted(bookings):\n"
        "        if out and s <= out[-1][1] + 1:  # inclusive/touching\n"
        "            out[-1][1] = max(out[-1][1], e)\n"
        "        else:\n"
        "            out.append([s, e])\n"
        "    return sum(e - s + 1 for s, e in out)\n"),
    tests=(
        ((((1, 3), (3, 5)),), 5),
        ((((1, 2), (4, 5)),), 4),
        ((((5, 5),),), 1),
        ((((2, 4), (1, 2), (6, 6)),), 5),
        (((),), 0),
    ),
    search_query="inclusive interval endpoints touching merges start <= last_end",
)

HARD_FAMILIES = {
    "bfs_visited_on_enqueue": HARD_BFS,
    "dijkstra_visited_on_push": HARD_DIJKSTRA,
    "dp_base_case": HARD_DP,
    "dsu_root_finding": HARD_DSU,
    "knapsack_item_reuse": HARD_KNAPSACK,
    "sliding_window_shrink": HARD_SLIDING,
    "binary_search_boundary": HARD_BINARY,
    "inclusive_endpoints": HARD_INCLUSIVE,
}

HARD_PREFIX=Problem(id="hard-range-queries",title="Many range totals",family="prefix_sum_off_by_one",
 statement="Given tuple a and tuple queries of (l,r) inclusive indices, return tuple of sums a[l..r] for each query.",
 naive_code="def solve(a,queries):\n pref=[0]\n for x in a: pref.append(pref[-1]+x)\n return tuple(pref[r]-pref[l] for l,r in queries)\n",
 guarded_code="def solve(a,queries):\n pref=[0]\n for x in a: pref.append(pref[-1]+x)\n return tuple(pref[r+1]-pref[l] for l,r in queries)\n",
 tests=((((1,2,3,4),((0,3),(1,1),(2,3))),(10,2,7)),(((5,),((0,0),)),(5,)),(((-1,2,-3),((0,2),(1,2))),(-2,-1)),(((10,20),((0,0),(1,1))),(10,20)),(((1,1,1),((0,2),)),(3,))),
 search_query="prefix sum off by one inclusive pref r+1")
HARD_GREEDY=Problem(id="hard-room-bookings",title="Most non-overlapping bookings",family="greedy_sort_by_end",
 statement="Bookings tuple of (start,end). Select max number non-overlapping (end<=next start allowed). Return count.",
 naive_code="def solve(b):\n cnt=0; last=-10**18\n for s,e in sorted(b):\n  if s>=last: cnt+=1; last=e\n return cnt\n",
 guarded_code="def solve(b):\n cnt=0; last=-10**18\n for s,e in sorted(b,key=lambda x:x[1]):\n  if s>=last: cnt+=1; last=e\n return cnt\n",
 tests=(((((0, 10), (1, 2), (3, 4)),), 2), ((((0, 2), (2, 4), (4, 6)),), 3), ((((1, 5), (2, 3), (4, 6)),), 2), (((),), 0), ((((0, 1),),), 1)),
 search_query="greedy sort by end finish time activity")
HARD_TWOSUM=Problem(id="hard-pair-count",title="Count pairs summing target",family="two_sum_self_pairing",
 statement="Tuple a, target. Count index pairs i<j with a[i]+a[j]==target.",
 naive_code="def solve(a,t):\n seen={}; c=0\n for x in a:\n  seen[x]=seen.get(x,0)+1\n  c+=seen.get(t-x,0)\n return c\n",
 guarded_code="def solve(a,t):\n seen={}; c=0\n for x in a:\n  c+=seen.get(t-x,0)\n  seen[x]=seen.get(x,0)+1\n return c\n",
 tests=((((3,),6),0),(((3,3),6),1),(((1,2,3,4),5),2),(((2,2,2),4),3),(((1,1,2),3),2)),
 search_query="two sum check complement before insert self pairing")
HARD_MOD=Problem(id="hard-carousel",title="Carousel position after moves",family="negative_modulo_wrap",
 statement="Carousel n seats 0..n-1, start s, moves tuple of steps (negative backwards). Return final seat.",
 naive_code="def solve(n,s,moves):\n pos=s+sum(moves)\n r=abs(pos)%n\n return r if pos>=0 else -r\n",
 guarded_code="def solve(n,s,moves):\n return (s+sum(moves))%n\n",
 tests=(((5,0,(-1,)),4),((5,2,(3,)),0),((4,1,(-6,)),3),((3,0,(0,)),0),((7,6,(2,-3)),5)),
 search_query="negative modulo wrap circular index")
HARD_MONO=Problem(id="hard-warmer-wait",title="Days until warmer",family="monotonic_stack_next_greater",
 statement="Tuple temps. Return tuple wait days until strictly warmer day, 0 if none.",
 naive_code="def solve(a):\n return tuple(1 if i+1<len(a) and a[i+1]>a[i] else 0 for i in range(len(a)))\n",
 guarded_code="def solve(a):\n ans=[0]*len(a); st=[]\n for i,x in enumerate(a):\n  while st and a[st[-1]]<x:\n   j=st.pop(); ans[j]=i-j\n  st.append(i)\n return tuple(ans)\n",
 tests=((((73,74,75,71,69,72,76,73),),(1,1,4,2,1,1,0,0)),(((30,30,30),),(0,0,0)),(((5,4,3),),(0,0,0)),(((1,3,2,4),),(1,2,1,0)),(((2,),),(0,))),
 search_query="monotonic stack next greater unresolved indices")
HARD_HEAP=Problem(id="hard-topk-threshold",title="Kth highest score",family="heap_kth_index",
 statement="Tuple scores, k 1-indexed. Return kth highest score (duplicates count).",
 naive_code="def solve(a,k):\n return sorted(a,reverse=True)[k]\n",
 guarded_code="def solve(a,k):\n return sorted(a,reverse=True)[k-1]\n",
 tests=((((5,1,9),1),9),(((5,1,9),3),1),(((7,7,7),2),7),(((3,2),2),2),(((10,),1),10)),
 search_query="kth largest one indexed k minus one")
HARD_XOR=Problem(id="hard-xor-queries",title="Xor range queries",family="xor_prefix_range",
 statement="Tuple a, queries (l,r) inclusive. Return tuple xor of a[l..r] each.",
 naive_code="def solve(a,q):\n pref=[0]\n for x in a: pref.append(pref[-1]^x)\n return tuple(pref[r]^pref[l] for l,r in q)\n",
 guarded_code="def solve(a,q):\n pref=[0]\n for x in a: pref.append(pref[-1]^x)\n return tuple(pref[r+1]^pref[l] for l,r in q)\n",
 tests=((((1,2,3),((0,2),(1,1))),(0,2)),(((5,),((0,0),)),(5,)),(((4,4),((0,1),)),(0,)),(((1,2,4),((0,0),(2,2))),(1,4)),(((7,7,7),((0,2),)),(7,))),
 search_query="prefix xor pref r+1 inclusive")
HARD_SORT=Problem(id="hard-leaderboard",title="Leaderboard order",family="sort_tiebreak_order",
 statement="Entries tuple (name,score). Return tuple names sorted score descending, ties name ascending.",
 naive_code="def solve(e):\n return tuple(n for n,s in sorted(e,key=lambda x:-x[1]))\n",
 guarded_code="def solve(e):\n return tuple(n for n,s in sorted(e,key=lambda x:(-x[1],x[0])))\n",
 tests=((((('bob',10),('amy',10),('cy',5)),),('amy','bob','cy')),(((('z',1),('a',2)),),('a','z')),(((('b',3),('a',3)),),('a','b')),(((('x',0),),),('x',)),(((('m',5),('n',5),('a',5)),),('a','m','n'))),
 search_query="sort tiebreak score descending name ascending")
HARD_FAMILIES.update({
 "prefix_sum_off_by_one":HARD_PREFIX,"greedy_sort_by_end":HARD_GREEDY,
 "two_sum_self_pairing":HARD_TWOSUM,"negative_modulo_wrap":HARD_MOD,
 "monotonic_stack_next_greater":HARD_MONO,"heap_kth_index":HARD_HEAP,
 "xor_prefix_range":HARD_XOR,"sort_tiebreak_order":HARD_SORT})
