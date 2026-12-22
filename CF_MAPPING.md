# Seed families ↔ real Codeforces problems

The 40 seed problems are self-written minimal reproductions of classic
pitfalls — not scraped statements. To show each family is a real
contest failure mode (not an invented toy), 10 families are mapped
below to real Codeforces problems where the same edge case decides
AC/WA. Problem ids and names verified 2026-12-22 against the official
Codeforces API (`problemset.problems`).

| Seed family | Real CF problem | Same pitfall |
|---|---|---|
| binary_search_boundary | [1201C Maximum Median](https://codeforces.com/problemset/problem/1201/C) (1400, binary search) | largest feasible value: upper-midpoint / boundary direction |
| dijkstra_visited_on_push | [20C Dijkstra?](https://codeforces.com/problemset/problem/20/C) (1900, shortest paths) | stale heap entries must be skipped, not finalized on push |
| dsu_root_finding | [1213G Path Queries](https://codeforces.com/problemset/problem/1213/G) (1800, dsu) | component size lives on the root; counting via parent breaks |
| prefix_sum_off_by_one | [1741C Minimize the Thickness](https://codeforces.com/problemset/problem/1741/C) (1100, two pointers) | segment-sum boundaries / empty-prefix handling |
| inclusive_endpoints | [1367C Social Distance](https://codeforces.com/problemset/problem/1367/C) (1300, greedy) | touching endpoints: distance-k spacing inclusive vs exclusive |
| anagram_frequency_counts | [1490F Equalize the Array](https://codeforces.com/problemset/problem/1490/F) (1500, data structures) | frequency-of-frequencies counting, not set membership |
| heap_kth_index | [1352C K-th Not Divisible by n](https://codeforces.com/problemset/problem/1352/C) (1200, math) | k-th element indexing off by one at block boundaries |
| grid_boundary_neighbors | [510B Fox And Two Dots](https://codeforces.com/problemset/problem/510/B) (1500, dfs) | grid neighbour bounds + visited timing in cycle search |
| dp_base_case | [189A Cut Ribbon](https://codeforces.com/problemset/problem/189/A) (1300, dp) | unreachable/base states must stay -inf, not 0 |
| knapsack_item_reuse | [474D Flowers](https://codeforces.com/problemset/problem/474/D) (1700, dp) | iteration direction decides item reuse (0/1 vs unbounded) |
| bfs_visited_on_enqueue | [580C Kefa and Park](https://codeforces.com/problemset/problem/580/C) (1500, dfs/graphs) | mark visited when enqueued/pushed, carry state down the path |

How to read this: solving the seed transfer problem with the recalled
lesson is the controlled experiment; the CF problem is where a human
or agent would meet the same lesson in the wild. Upsolve Memory's
Coach queues exactly that CF problem next.
