# Upsolve Memory — mistake-family checklists

Knowledgebase document for the Upsolve Memory datapack: one
checklist per mistake family (20 families, 40 seed problems).
Each section is tagged with its family so retrieval hits can be
attributed to the family they guard against.

## inclusive_endpoints
[upsolve-memory family=inclusive_endpoints] Checklist for inclusive_endpoints (training: Merge overlapping intervals; transfer: Insert an interval).
Sort by start. Decide inclusive vs half-open endpoints from the statement before coding; touching inclusive intervals merge (start <= last_end). Test: empty input, single interval, touching endpoints, one interval fully inside another.

## binary_search_boundary
[upsolve-memory family=binary_search_boundary] Checklist for binary_search_boundary (training: First occurrence in sorted array; transfer: First day price reaches target).
State the invariant and interval convention first; prefer half-open [lo, hi) with hi=mid on a[mid] >= x. Never return an arbitrary equal mid when duplicates exist. Test: duplicates, x below all, x above all, empty array.

## prefix_sum_off_by_one
[upsolve-memory family=prefix_sum_off_by_one] Checklist for prefix_sum_off_by_one (training: Inclusive range sum; transfer: Total of a contiguous slice).
Write down what pref[i] means (pref[i] sums a[:i]) before using it; inclusive a[l..r] is pref[r+1]-pref[l]. Test: l=0, l=r, full range.

## dp_base_case
[upsolve-memory family=dp_base_case] Checklist for dp_base_case (training: Climbing stairs; transfer: Tile a 2xn board).
Enumerate n=0,1,2 by hand before coding the recurrence; the empty state usually counts as one way (dp[0]=1) and seeds later states. Test n=0 explicitly.

## knapsack_item_reuse
[upsolve-memory family=knapsack_item_reuse] Checklist for knapsack_item_reuse (training: 0/1 knapsack; transfer: Pick items within budget).
Decide 0/1 vs unbounded before choosing loop direction: reverse capacity iteration for 0/1 (each item once), forward only for unbounded. Test one item with capacity for several copies.

## greedy_sort_by_end
[upsolve-memory family=greedy_sort_by_end] Checklist for greedy_sort_by_end (training: Maximum non-overlapping activities; transfer: Maximum meetings in one room).
For activity/meeting selection sort by finish (end) time, then take every activity starting at or after the last taken end. Sorting by start lets one long activity block many short ones. Test: one long activity vs two short ones, touching activities.

## bfs_visited_on_enqueue
[upsolve-memory family=bfs_visited_on_enqueue] Checklist for bfs_visited_on_enqueue (training: Distinct nodes within k hops; transfer: Towns reachable within k roads).
Mark a node visited (or set its distance) when enqueueing it, not when dequeueing; otherwise two parents enqueue the same node and it is processed/counted twice. Test: diamond graph, triangle, k=0.

## two_sum_self_pairing
[upsolve-memory family=two_sum_self_pairing] Checklist for two_sum_self_pairing (training: Two distinct elements sum to target; transfer: Two items exactly spend the budget).
One pass: check whether target-v was already seen, then insert v. Preloading the whole array lets an element pair with itself when target == 2*v. Test: single half-target element (False), duplicated half-target pair (True).

## sliding_window_shrink
[upsolve-memory family=sliding_window_shrink] Checklist for sliding_window_shrink (training: Longest subarray with sum at most k; transfer: Longest streak within a spending budget).
Expand right, then shrink left while the constraint is violated; never reset the window to the current element, because the optimal window may start inside the old one. Test: optimum crossing the reset point, single element already over budget, all-equal values.

## dijkstra_visited_on_push
[upsolve-memory family=dijkstra_visited_on_push] Checklist for dijkstra_visited_on_push (training: Shortest path in a weighted graph; transfer: Cheapest route between cities).
Push every improved distance; on pop, skip stale entries (popped distance greater than recorded best). Marking visited at first discovery freezes a possibly long path. Test: long direct edge vs short detour, unreachable target.

## negative_modulo_wrap
[upsolve-memory family=negative_modulo_wrap] Checklist for negative_modulo_wrap (training: Position on a circular track; transfer: Hour after a time shift).
Decide the target range first (0..n-1) and use a true modulo wrap; sign-preserving remainder returns negative indices for backwards moves. Test: step back past zero, full laps, negative delta larger than n.

## float_tolerance_equality
[upsolve-memory family=float_tolerance_equality] Checklist for float_tolerance_equality (training: Do the prices add up to the target?; transfer: Do the measurements hit the total?).
Never test computed floats with ==; use abs(a-b) <= eps with eps stated in the problem (1e-9 here). Test: tenths summing to a round number, a near-miss just outside eps.

## monotonic_stack_next_greater
[upsolve-memory family=monotonic_stack_next_greater] Checklist for monotonic_stack_next_greater (training: Next greater element for each position; transfer: Next warmer temperature).
Scan left to right with a stack of unresolved indices whose values are decreasing; a new larger value resolves every smaller index on top. Equal values do not resolve (strictly greater). Test: decreasing array, duplicates, late spike.

## heap_kth_index
[upsolve-memory family=heap_kth_index] Checklist for heap_kth_index (training: K-th largest element (1-indexed k); transfer: K-th highest score).
Confirm whether k is 1-indexed before coding; k=1 must return the maximum. With a min-heap keep exactly k elements, its top is the answer. Test k=1, k=n, duplicates counting separately.

## anagram_frequency_counts
[upsolve-memory family=anagram_frequency_counts] Checklist for anagram_frequency_counts (training: Are two strings anagrams?; transfer: Is one string a permutation of another?).
Compare frequency maps, not sets: increment for s, decrement for t, fail on any negative count; lengths must match first. Test: aab vs abb, different lengths, empty strings.

## grid_boundary_neighbors
[upsolve-memory family=grid_boundary_neighbors] Checklist for grid_boundary_neighbors (training: In-bounds neighbours of a grid cell; transfer: Legal moves on a board).
For each of the 4 directions check 0 <= nr < rows and 0 <= nc < cols before accepting; negative indices silently wrap in Python. Test: four corners, edges, 1x1 grid.

## dsu_root_finding
[upsolve-memory family=dsu_root_finding] Checklist for dsu_root_finding (training: Count connected components (DSU); transfer: How many teams after merges?).
Implement find with path compression and union by attaching roots; never compare or count raw parent pointers. Components are distinct roots. Test: chain unions, no edges, self-loop.

## xor_prefix_range
[upsolve-memory family=xor_prefix_range] Checklist for xor_prefix_range (training: XOR of subarray a[l..r]; transfer: XOR of a segment).
Define pref[i] = xor of a[:i] (pref[0]=0); range xor l..r is pref[r+1]^pref[l] because xor is its own inverse. Test l=0, l=r, values that cancel in pairs.

## sort_tiebreak_order
[upsolve-memory family=sort_tiebreak_order] Checklist for sort_tiebreak_order (training: Leaderboard order; transfer: Contest ranking with ties).
Read the tie rule from the statement and encode all keys in one tuple, negating numeric keys for descending order; do not rely on sort stability/input order. Test ties in adversarial input order.

## floor_division_negative
[upsolve-memory family=floor_division_negative] Checklist for floor_division_negative (training: Floor division with negatives; transfer: Bucket index for signed values).
Decide floor vs truncation from the statement: Python // floors, int(a/b) truncates toward zero and also loses precision on big ints. Test negative non-multiples and exact multiples.
