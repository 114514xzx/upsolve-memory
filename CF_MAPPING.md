# Seed families ↔ real Codeforces problems

The 40 seed problems are self-written minimal reproductions of classic
pitfalls — not scraped statements. To show each family is a real
contest failure mode (not an invented toy), all 20 families are mapped
below to real Codeforces problems where the same edge case decides
AC/WA. First 11 rows: ids/names verified 2026-12-22 against the official
Codeforces API (`problemset.problems`). Remaining 9 rows added
2026-12-23, verified against Codeforces problemset mirrors/editorials
(rating/tags cross-checked; 280B = 1800).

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

| greedy_sort_by_end | [1141F2 Same Sum Blocks (Hard)](https://codeforces.com/problemset/problem/1141/F2) (1900, data structures, greedy) | per fixed block sum, max disjoint blocks = interval scheduling sorted by ending index |
| two_sum_self_pairing | [31A Worms Evolution](https://codeforces.com/problemset/problem/31/A) (1200, implementation) | distinct indices i,j,k with a[i]=a[j]+a[k]; value-only lookup reuses one element twice |
| sliding_window_shrink | [279B Books](https://codeforces.com/problemset/problem/279/B) (1400, two pointers) | longest subarray sum <= t: shrink from left on overflow, never reset |
| negative_modulo_wrap | [1365C Rotation Matching](https://codeforces.com/problemset/problem/1365/C) (1400, greedy, implementation) | rotation offset (pos_a-pos_b) % n must wrap into 0..n-1 or same shift splits buckets |
| float_tolerance_equality | [1359C Mixing Water](https://codeforces.com/problemset/problem/1359/C) (1700, binary search, math) | closest match (see caveat): float comparison of averages loses tie cases; needs epsilon-aware / exact comparison |
| monotonic_stack_next_greater | [280B Maximum Xor Secondary](https://codeforces.com/problemset/problem/280/B) (1800, data structures, implementation, two pointers) | decreasing stack: new element resolves every smaller unresolved element to its left |
| xor_prefix_range | [1747D Yet Another Problem](https://codeforces.com/problemset/problem/1747/D) (1900, binary search, bitmasks, constructive algorithms) | segment xor via prefix xor; shifting either index drops a[r] or adds a[l-1] |
| sort_tiebreak_order | [166A Rank List](https://codeforces.com/problemset/problem/166/A) (1100, implementation, sortings) | solved desc, penalty asc on ties; sorting by solved only picks the wrong team |
| floor_division_negative | [1237A Balanced Rating Changes](https://codeforces.com/problemset/problem/1237/A) (1000, implementation, math) | floor(a_i/2) for negative odd a_i: truncating division gives the ceiling |

How to read this: solving the seed transfer problem with the recalled
lesson is the controlled experiment; the CF problem is where a human
or agent would meet the same lesson in the wild. Upsolve Memory's
Coach queues exactly that CF problem next.

Caveat: `float_tolerance_equality` has no clean Codeforces match —
CF inputs are integers and real-valued answers use a tolerance
checker. 1359C is the closest real failure mode (float comparison
precision deciding AC/WA); the robust fix there is epsilon-aware or
exact cross-multiplied comparison. The other 19 rows are direct
pitfall matches.
