<thinking>
We need to think carefully.

We have operations. Operation 1 on (L,R) sets x_j = 1 for j in [L,R]. Operation 2 sets x_j = 1 for j not in [L,R] (i.e., in [1,L-1] ∪ [R+1,N]).

Note operations only set to 1, never reset. So the final x_j = 1 iff some operation covers j (with op1 covering [L,R] or op2 covering complement).

We need all positions covered. Order doesn't matter since operations just set to 1 — final state is union of covered sets. So we need to choose a subset S of operations such that the union of their "covered" sets is [1,N], minimizing |S|.

Each operation covers an interval (op1) or complement of interval (op2 = two intervals).

So: we need minimum number of intervals/chains to cover [1,N] where each operation gives either one interval [L_i, R_i] or two intervals [1, L_i-1] and [R_i+1, N].

We need minimum subset covering everything. This is a set cover but with structure. Let's think.

Case: if we use only op1 operations, we need a set of intervals whose union covers [1,N] — minimal number of intervals to cover a segment: classic greedy. Note intervals are given; we need to cover [1,N] with union of chosen intervals.

If we use op2 operations, they cover the outer parts.

Hmm, but mixing. Let's think about the structure: The uncovered set must be empty. Let's think of choosing a subset T of operations to be op2 (complement covering) and rest op1 or 0.

Actually think of it as: choose k = number of operations with cost 1. We need union of chosen sets = [1,N].

Alternative approach: think of positions 1 and N. Position 1 is covered by op1 with L_i = 1, or by op2 with R_i > 1 (since complement [1, L-1] ∪ [R+1, N] contains 1 iff L-1 >= 1 i.e. L >= 2). Similarly position N covered by op1 with R_i = N, or op2 with L_i > 1... wait op2 covers [R+1, N] which contains N iff R < N, i.e., R <= N-1.

Hmm, greedy: Let's think about a classic approach. This is AtCoder problem... Let me recall: "There is an integer sequence x" — ARC? Let me think about the structure.

Let's think: the key insight. Consider the answer possibilities. Since operations only add coverage, and each op1 covers a contiguous interval, op2 covers a "complementary interval" (two end pieces).

We want minimum number of chosen operations covering [1,N].

Observation: If we choose a set of operations, each op1 covers [L_i, R_i]. The union of intervals covers [1,N] iff... Standard greedy: sort intervals by L, take the one with max R among L <= 1, etc.

But we want to minimize count and there are up to 200000 operations and N up to 1e6.

Idea: think about how many operations we need. Let's think in terms of: the union of chosen op1 intervals must be [1,N] possibly with gaps filled by op2 operations which cover the leftmost part [1, a] and rightmost part [b, N].

So essentially: choose a set of op2 ops which cover [1, p] ∪ [q, N] (with p = max(L_i - 1) among chosen, q = min(R_i + 1) among chosen... careful, each op2 covers [1, L_i-1] and [R_i+1, N]). Then the remaining middle part [p+1, q-1]... Actually the op2 ops cover [1, P] and [Q, N] where P = max over chosen of (L_i - 1), Q = min over chosen of (R_i + 1). Then the middle interval [P+1, Q-1] must be covered by op1 ops. But op1 ops may also extend beyond.

Hmm, but we want minimum total. Let's think of the total cost possibilities: Since each op1 covers an interval, and each op2 covers two end pieces, maybe the answer is small: I suspect the answer is at most something like O(sqrt?) Hmm no.

Let's think again. Let's consider: total cost K. We need minimal K. Let's think about what configurations matter.

Claim: In an optimal solution, the number of op2 operations used is at most... hmm.

Let's think about it differently. Let's denote for op1 ops, intervals; for op2 ops, complements.

Approach: The union must be [1,N]. Consider the "gaps". Suppose we use op2 ops: each op2 covers left prefix up to L-1 and right suffix from R+1. So the union of all op2 covers [1, maxL-1] and [minR+1, N].

Let's parametrize: choose some op2 ops; then remaining uncovered set is [maxL, minR] minus op1 coverage... Actually uncovered = [1,N] \ ([1, A] ∪ [B, N] ∪ op1 union) where A = max L_i - 1 over chosen op2, B = min R_i + 1 over chosen op2. So uncovered region is contained in [A+1, B-1] and we need op1 intervals to cover [A+1, B-1].

Total cost = #op2 + #op1 needed to cover [A+1, B-1] with intervals from the op1-eligible set (all operations, but each op used once; op1-eligible = the remaining operations; note an operation chosen as op2 can't be used as op1; but if it's used as op1 and as op2? no, one op per operation).

Hmm, complexity: we need to consider many combos. But intuitively the optimal answer is small-ish? Let's check: could the answer be large, like needing many op1 ops? Yes: sample 3 gives 2. Consider N large and intervals all small covering [1,N] exactly with many pieces — then answer could be up to N-1? E.g., intervals [1,1],[2,2],... but M ≤ 200000 and N up to 1e6, so M < N possible only if some positions uncovered. If the answer is large, e.g., N = 200000 with intervals [i,i], answer = 200000 op1's. So the answer can be up to M.

So we need an efficient algorithm.

Let me think about the structure more concretely. Standard approach: think of the problem as a shortest path / DP.

Let me think about the minimal number of intervals needed to cover [1,N] using given intervals (each used once), greedily: sort by left endpoint; classic: cur = 1, best = max R over intervals with L <= cur; if best < cur then infeasible; count++.

Now with op2 ops: each op2 covers [1, L-1] and [R+1, N]. Using op2 essentially "handles the ends".

Let me define: For a solution with cost K, we have some set of operations. Let's think of it as: the union of op1 intervals ∪ [1,A] ∪ [B,N] = [1,N] where A,B come from op2 ops.

Hmm, here's a thought: the total number of op1 intervals used in an optimal cover of [A+1, B-1]... For a fixed region, minimal cover is via greedy. And the trade-off: using more op2 ops extends A and B, shrinking the middle.

Alternative viewpoint: think of the final union as covering everything. Positions 1..N. Consider the "boundary" structure.

Let me think about the problem as covering with intervals where op1 gives [L,R] and op2 gives [1,L-1] and [R+1,N]. Note that op2 is essentially two "half-lines". Hmm.

Maybe there's a neat known solution. Let me search memory: This is AtCoder ABC ... "Set All 1"? Hmm. Actually it might be from AtCoder Beginner Contest 353 or similar? Let's think: "Operation 0: do nothing, cost 0. Operation 1: set x_j = 1 for L<=j<=R, cost 1. Operation 2: set x_j = 1 for j not in [L,R], cost 1." Hmm, this smells like ARC problem "01 Sequence"? Or maybe it's "AGC" ... Let me just solve it.

Let me think about small possibilities:

Case 1: There's an operation with op1 covering [1,N] entirely (L=1, R=N). Then cost 1 with just that op. More generally, one operation can cover everything if op1 with L=1,R=N (covers all), or op2 with L>R? not possible since L<=R, op2 with L<=R: covers [1,L-1] and [R+1,N]; if L=1 and R=N, op2 covers nothing. So single-op solution exists iff some op has (L=1 and R=N) as op1. Wait op2 with L=1, R=N covers nothing. op1 covers all iff L=1,R=N.

Hmm, but with two ops: e.g., op2 with L=2, R=N: covers [1,1] and nothing. op1 [2,N]. Etc.

Let's think about DP over the "cover frontier". Since operations only add coverage, and the coverage sets are intervals or complements, an optimal solution can be described as: the union covers [1,N].

Let me think about a cleaner combinatorial characterization. Sort operations. Let's think of the leftmost part: to cover position 1, we need an op with (op1 and L=1) or (op2 and L>=2). Similarly position N: (op1 and R=N) or (op2 and R<=N-1).

I think a good model: Let's think about which operations to use as "type 1" forming intervals, and note that using an op2 gives coverage of prefix [1,L-1] and suffix [R+1,N].

Key insight attempt: In an optimal solution, the op2 operations used form a "nested" structure: the best op2 for the left is the one maximizing L-1, and the best for the right minimizing R+1. But an op2 can serve both. Hmm.

Let's define: we choose a set S1 of operations used as op1, and S2 used as op2 (disjoint). Union condition: [1,N] ⊆ (∪_{S1} [L,R]) ∪ [1, max_{S2}(L-1)] ∪ [min_{S2}(R+1), N].

Let A = max_{S2}(L-1) (0 if empty), B = min_{S2}(R+1) (N+1 if empty). Then condition: [A+1, B-1] ⊆ ∪_{S1}[L,R].

Cost = |S1| + |S2|.

To minimize: for a given "middle region" [a+1, b-1], we want minimal cost. Note A is determined by the op2 with max L; B by op2 with min R. Given we want A large and B small, ideally we want one op2 with large L and another with small R. But we could also use one op2 for the left (max L-1) and one for the right (min R+1) — 2 ops. Or use a single op2 that has both large L-1 and small R+1: that requires L large and R small — but L<=R so L-1 <= R < R+1... Actually we need [1,L-1] to cover left and [R+1,N] to cover right; a single op2 covers left prefix and right suffix. If we use just one op2 to cover a lot on both sides, we get [1, L-1] and [R+1, N] covered, leaving middle [L, R] which needs op1 coverage.

Hmm OK so let's think of the structure: Suppose we use k op2 operations. The left coverage is [1, A] where A = max(L_i - 1), right coverage [B, N] with B = min(R_i+1). We want the middle [A+1, B-1] covered by op1 ops.

Now here's the thing: minimal op1 cover of [A+1, B-1] using all available intervals (excluding those used as op2). To minimize cost, we'd want to use greedy.

Hmm, this seems like it could be complex, but let's think about the answer bound. Note that op2 usage: the number of distinct op2 operations used in an optimal solution — at most 2? Let's think: Suppose we use op2 ops S2. Only the max L and the min R matter. So we could reduce |S2| to 1 or 2: if the max-L op and min-R op are the same operation, then |S2| = 1 suffices; otherwise, we need at most 2 (choose the op achieving max L and the op achieving min R; but they must be distinct ops). So indeed, there's an optimal solution using at most 2 op2 operations! Because for any solution, let op* be the op2 with maximum L (giving A = L*-1), and op** the op2 with minimum R (giving B = R**+1). If op* == op**, then S2 = {op*} gives the same A, B. Otherwise S2 = {op*, op**} gives same A and B. And |S2| ≤ 2.

Great, so we consider three cases:
- Case 0: no op2 ops. Then need op1 intervals covering [1,N]: minimal count via greedy.
- Case A: exactly one op2 (op i): then A = L_i - 1, B = R_i + 1, and need op1 intervals (from other ops, excluding i) covering [A+1, B-1] = [L_i, R_i]. Interesting: need to cover [L_i, R_i] with other ops' op1 intervals!
- Case B: two op2 ops i, j: A = max(L_i-1, L_j-1), B = min(R_i+1, R_j+1); need op1 intervals covering [A+1, B-1]. Note if A+1 > B-1 then no op1 needed (cost 2). Condition to cover: [A+1, B-1] ⊆ ... So we need the middle covered.

Hmm, in case B, the middle region is [max(L_i,L_j), min(R_i,R_j)] roughly (since A+1 = max L, B-1 = min R). So we need op1 intervals from ops other than i,j to cover [max(L_i,L_j), min(R_i,R_j)].

Interesting. Now, minimal interval cover computations: For a query "cover segment [a,b] with minimum number of intervals from a given set", that's a classic problem with segment tree / sparse table. And with the constraint that we exclude 1 or 2 specific operations. Hmm, that's annoying but maybe manageable.

But wait — the number of candidate op2 ops is M, and case A requires computing minimal cover of [L_i, R_i] excluding op i, for all i: that's M queries, each expensive. Hmm. M = 200000. Need something smarter.

Let's think more.

Let me reconsider. Let's define f(a, b) = minimum number of op1 intervals (from the full set, or a restricted set) needed to cover [a,b].

Case 0: cost = f(1, N) using all ops.
Case A: cost = 1 + f_{-i}(L_i, R_i) for some i.
Case B: cost = 2 + f_{-i,-j}(max(L_i,L_j), min(R_i,R_j)).

Hmm. Note that in Case A, we need to cover [L_i, R_i] with other intervals. Since intervals that are contained in [L_i, R_i]... Actually we need to cover exactly [L_i, R_i]; intervals partially overlapping can help at the edges.

Hmm, this is getting complicated. Let's think about whether there's a simpler characterization.

Alternative thought: think greedily. Since all coverage sets are "1" sets and we want to cover [1,N].

Let me think about it as: the answer is small in many cases. Let's think about the possible answers:
- 1: exists op with op1 = full range.
- 2: e.g., two op1 covering [1,x] and [x+1,N]; or one op1 + one op2; or two op2's covering everything; etc.

Hmm, I recall a problem like this: AtCoder AGC 004? Hmm.

Let me think about the structure differently: think of the positions in terms of "coverage requirements". Consider a solution with cost K. The op1 intervals union is a set of intervals; the union of the whole thing is [1,N]. Let's think about the connected components of the union of op1 intervals... Actually let's think about the final covering as follows:

The chosen op1 intervals: their union U. The op2 ops add prefix [1,A] and suffix [B,N]. For full coverage: [1,A] ∪ U ∪ [B,N] = [1,N].

Let U's connected components be C_1, ..., C_t (sorted). Then coverage fails iff there's a gap between [1,A] and the leftmost component that starts > A+1, or a gap between consecutive components, or gap between rightmost component ending < B-1 and [B,N].

Hmm.

Let me think about a DP/greedy approach that's efficient:

Greedy approach for the whole problem: We process from left. Hmm.

Alternatively, think of it as a shortest-path problem on states (position, remaining?) — no.

Let me reconsider the case analysis with more cleverness.

Case A: single op2 op i: we need to cover [L_i, R_i] with other op1 intervals. Note that any op j with L_j >= L_i and R_j <= R_i and j != i can't help extend beyond. But it can still be used inside.

Hmm, let me think about the total cost. Note that the answer is at least... Let's think about lower bounds: The answer is 0 iff N... wait N≥1 and x initialized to 0, so answer ≥ 1 unless... x must be all 1, and initially all 0, and only ops set to 1. If M ≥ 1 then we could... well, answer 0 impossible for N ≥ 1. So answer ≥ 1.

Hmm, let's think about the problem from the "minimum number of operations" perspective in a cleaner way.

Reformulate: We want min |S| such that ∪_{i in S} c_i = [1,N], where c_i is interval or complement-of-interval.

This is like a "minimum set cover" with interval structure. Equivalent: think of the maximum coverage point...

Let me think about it as: consider the sorted list of candidate op1 intervals. The minimal cover of a range [a,b]:

greedy_cover(a,b): cnt=0, cur=a; loop: pick interval with L <= cur maximizing R among unused; if maxR < cur: fail; cnt++, cur = maxR+1. Until cur > b.

For case B: we need to cover middle [maxL, minR]. Hmm.

Let me think about how to handle the "excluding specific ops" issue. Perhaps we can note that:

In case A (single op2 = op i), we need to cover [L_i, R_i]. Suppose the optimal op1 cover of [L_i, R_i] uses intervals J_1..J_k. If i itself is among the ops, we could... well, we exclude i. But note: if interval_i = [L_i, R_i], then using op1 for i would cover [L_i, R_i] fully with 1 op — that's the "no op2 needed" case? No wait, op1 for i covers [L_i,R_i] but the rest of [1,N] must also be covered.

Hmm, let's think about it in terms of the overall structure. Actually here's a cleaner way to think about the whole problem:

Total union must be [1,N]. Let's think of choosing the set S. The union of op1's of S1 and the two "wings" from op2's.

Alternative approach: Since at most 2 op2's are used, and they define A and B with A+1 = max L of op2 set, B-1 = min R of op2 set, we can enumerate over A and B "levels". Hmm, but the number of distinct (A,B) pairs is large.

Hmm, maybe think about it as: the answer is at most 2 + (something small)? No — case 0 can need many.

Wait. Let's reconsider: if we don't use any op2, we need op1 intervals covering [1,N]. If we use op2 ops, they cover the ends. But using op2's only helps if... Let's think: if the min cover using op1's only requires k ops, and using 2 op2's requires 2 + m ops. Could 2+m be much less than k? Yes: e.g., many small intervals covering the middle, plus op2 ops covering the ends.

Hmm OK. Let's think about how to compute all this efficiently.

Let's define the standard structure: For minimal covering of [a,b] with intervals (ignoring the exclusion of specific ops), we can use a sparse-table-based jump: define next[pos] = the smallest reachable frontier... Actually the standard greedy: define f(pos) = max{R_j : L_j <= pos} (over available intervals). Then greedy: cur = a; repeatedly cur = f(cur)+1. Number of steps = number of ops. With a "binary lifting" over the doubling of this function: g(pos) = f(f(pos)... ) hmm, we can define up[k][pos] = position after 2^k greedy steps. Then min steps to cover [a,b] = min t with up[t][a] > b. That's O(log) per query with O(N log N) precompute (N up to 1e6, log ~ 20 → 2e7 entries, too much memory in Python).

Hmm, in Python with N = 1e6, memory is a big constraint. Let's think about smarter approach.

Let's reconsider the problem to find a simpler characterization.

Think about the problem again:

We need to cover [1,N]. Consider the operations. Let's think about which operations are "useful".

Observation: For op1 ops, an interval [L,R] dominates another interval [L', R'] if L <= L' and R >= R'. So we only need to keep, for each L, the max R. Then we have a Pareto-front set of intervals. Similarly for op2: op2 with (L,R) dominates op2 with (L', R') if L >= L' and R <= R' (bigger prefix, bigger suffix). So keep Pareto frontier: for each L, minimal R? Let's define: op2 i is better than op2 j for left if L_i > L_j; better for right if R_i < R_j. So we want, for the left, max L; for the right, min R; Pareto set: ops where L is a "record max" as R decreases... Let's just say we sort by L descending and keep those with strictly decreasing R.

Now, in an optimal solution, which ops are used as op1? Only Pareto-optimal ones (among op1 candidates), since replacing a used op by a dominating op never hurts (coverage only grows). Similarly for op2.

So we can reduce to Pareto sets P1 (for op1) and P2 (for op2), with |P1| + |P2| ≤ M. Actually the sizes could each be up to M.

Hmm, but the domination argument: In case A, we exclude op i from use. The domination might use op i. Hmm.

Let's think about the structure of the optimal solution more concretely, thinking of the union.

Let me think about the final answer's structure: Let's consider the solution as covering [1,N]. Let me define things in terms of "the leftmost coverage" etc.

Alternative idea: think of the problem as a two-phase thing. Note that op2's coverage includes both ends. Let's think about the case where we use op2 ops:

Suppose we use op2 ops to cover [1,A] and [B,N] with A >= 1 (A = max L - 1 ≥ 1 requires L ≥ 2) and B <= N (B = min R + 1 ≤ N requires R ≤ N-1). And the middle [A+1, B-1] must be covered by op1's. If A >= B-1, then done with just op2's (cost = number of op2's used ≤ 2).

Now, here's a thought: the minimal number of op1's to cover [a, b]: Let's call it c(a,b). Then:

- Case 0: c(1, N) using all ops as op1 candidates (each op used as op1; note an op used as op1 must be in S1 and we need distinct ops).
- Case A(i): 1 + c_{-i}(L_i, R_i).
- Case B(i,j): 2 + c_{-i,-j}(max(L_i,L_j), min(R_i,R_j)).

Hmm, but actually in case A(i) we could also just note that covering [L_i, R_i] with op1 intervals: the interval i itself covers [L_i,R_i] trivially but it's used as op2.

Let me think about how large the answer can be and whether there's a smarter characterization.

Alternative approach: think of the problem as a graph/shortest path where the state is the "current covered frontier" from left and from right? Hmm.

Hmm, let's think about the problem from a different angle: maybe think of it as: we choose ops one by one; each op extends coverage. Since ops are unordered, but coverage union must be [1,N].

Let's think about the greedy from both ends: Actually here's a cleaner idea: think of the problem as covering with intervals where each op2 = complement. Equivalent to: choose S; the union is [1,N]. 

Let me think about the structure of an optimal solution in case 0 (no op2): minimal interval cover greedy. Cost = greedy count.

Case with op2: Let's think about what op2's do: they cover the wings. The remaining middle must be covered by op1's. Note that the middle region [A+1, B-1] where A+1 = max L over op2 set, B-1 = min R over op2 set.

Key realization: in case B with two op2's i and j, the middle is [max(L_i,L_j), min(R_i,R_j)]. Let's WLOG say L_i <= L_j so max L = L_j; and R_i, R_j: min R. Two sub-cases: if L_i <= L_j and R_i >= R_j: middle = [L_j, R_j] = interval j (as op1). If L_i <= L_j and R_i <= R_j: middle = [L_j, R_i]. Hmm.

So in case B, we need to cover an interval which is one of: interval of i, interval of j, or intersection [max L, min R].

Since we're trying to minimize, the middle is small when i and j "cross" a lot.

OK here's another thought: maybe the intended solution is much simpler. Let me reconsider the problem statement: maybe the operations are performed in order and... no, order doesn't matter as we established (setting to 1 is monotone; final value = OR of all operations' effects). Yes.

So this is a set cover problem with special structure. Let me think about the intended solution.

Hmm, let me look at this from the perspective: this looks like AtCoder ABC 331 E? No... Let me think about "x_j = 1 if L<=j<=R" — maybe it's from ABC "Many Segments"? Hmm.

Let me think about the answer possibilities more concretely. Claim: The answer is at most... hmm, no.

Let me try to think about how to compute case A for all i efficiently, plus case B.

Actually, wait. Let's reconsider. In case A(i): we use op i as op2, covering [1, L_i - 1] and [R_i+1, N], and we need op1 intervals covering [L_i, R_i]. But here's a thought: we could consider the "global" minimal cover of [1,N] differently.

Alternative formulation: Let's define the problem as: choose a set of ops, cost = size, union = [1,N].

Think of the op1 intervals used: their union is some set U which must satisfy: U ⊇ [A+1, B-1] where A,B from op2. Equivalently, [1,N] ⊆ U ∪ wings.

Hmm, let me think about a DP where we decide, in order of positions, ... 

Alternative approach: Let's define the "cost" as follows. For each position, we need coverage. Let's think about the leftmost uncovered point: In an optimal solution, consider the op that covers position 1 (or the leftmost...). Hmm.

Let me think about a cleaner algorithmic approach: 

Since at most 2 op2's are used, enumerate the possibilities smartly:

1. Compute c(1,N) = minimal op1-only cover (greedy). Call it K0 with assignment.
2. For case A(i): 1 + minimal cover of [L_i, R_i] excluding i.
3. For case B(i,j): 2 + minimal cover of [max(L_i,L_j), min(R_i,R_j)] excluding i, j.

For case B, note the middle region [max L, min R] ⊆ [L_i, R_i] ∩ [L_j, R_j]. Hmm.

Simplification for case B: since the middle is contained in both intervals i and j (as intervals? [max L, min R] ⊆ [L_i,R_i] and ⊆ [L_j,R_j] yes since max L ≥ L_i, min R ≤ R_i and similarly for j). So the middle is a sub-interval of interval_i ∩ interval_j.

Hmm, here's a thought: perhaps we can bound things. If we need to cover the middle with many op1's, then cost is large; we can cap the search: only consider solutions with cost ≤ some bound? Since the answer might be huge (like 200000), capping doesn't directly work, but maybe: the answer is min over cases; case 0 could be huge; case A/B might be smaller. Hmm.

Let me think about the structure of the minimal interval cover: c(a,b) computed greedily. Key: the greedy cover of [a,b] uses intervals; let's think about how to compute for all i in case A efficiently.

Hmm, maybe there's a monotonic structure: For case A(i), the region to cover is [L_i, R_i]. As i varies, these regions vary arbitrarily. Hmm.

Let me think about whether we can simplify: In case A(i), we need to cover [L_i, R_i] using op1 ops. But note: we could also use other op2 ops! Wait no — we assumed at most 2 op2's are needed, and in case A we use exactly 1. But maybe the optimal uses op2's for other reasons? No: we showed only max L and min R matter, so at most 2 op2's needed. But in case A, we have exactly one op2, i, and the middle [L_i, R_i] must be covered by op1's only (since using more op2's would change A and B). Wait, careful: if we use more op2's, then A and B change. The point is: the final solution's op2 set S2 has A = max L - 1 and B = min R + 1, determined by the extreme ops. So we can always shrink S2 to {argmax L} or {argmax L, argmin R}. So enumerating: S2 = ∅, S2 = {i} for each i, S2 = {i,j} for pairs. That covers all optimal solutions (with cost |S1|+|S2| where |S1| = minimal cover of the middle). Good, so the case analysis is complete. Now efficiency.

So we need:
(a) minimal cover of [1,N] with all ops as op1 candidates.
(b) for each i: minimal cover of [L_i, R_i] with all ops except i as op1 candidates. Then answer candidate 1 + that.
(c) for pairs: minimal cover of middle with all ops except i,j.

For (b) and (c) we need efficient computation. Hmm.

Let's think about the greedy cover algorithm and how "excluding one op" affects it.

Alternative: Let's define the greedy cover as a jump structure: from position p (meaning we need to cover [p, ...]), the greedy step goes to f(p)+1 where f(p) = max{R_j : L_j <= p}.

For minimal cover of [a,b]: start at a, apply jumps until > b.

Excluding op i: f_i(p) = max over j != i with L_j <= p of R_j. If the max is achieved uniquely by i, then f_i(p) = second max. So f_i(p) is either f(p) or the second-largest. Hmm.

Maybe there's a different approach: think about the problem as a shortest path in a graph with N+2 nodes? Let's think: state = position p (the frontier), transitions: using op j as op1 from frontier p (if L_j <= p) to f(p)+1... that's the greedy but it's not a shortest path since we want min ops.

Hmm, actually minimal number of jumps: it's a BFS-like on "positions" but with the "reachability" structure: we need min steps. With the function f (monotone non-decreasing), the greedy is optimal, and min steps to exceed b can be computed via doubling. The doubling table is O(N log N) which is too much memory for N=1e6 in Python. But maybe we can be smarter.

Hmm, wait. Let's reconsider. Maybe there's a much simpler characterization of the answer. Let me think about small cases and the structure.

Let's think: when is the answer 1? Only op1 with [1,N].

Answer 2 possibilities:
- two op1's covering [1,N] (e.g., [1,k] and [k+1,N], or overlapping but covering).
- one op1 + one op2.
- two op2's whose wings cover everything.

Answer 3, etc.

Hmm, I wonder if there's an approach based on: the answer is min over "the number of op1 ops needed to cover the middle", and the middle is determined by the op2 choices. And since the op2 choices that matter are limited to Pareto-optimal ops... Let's think about the Pareto frontier of op2 ops: sorted by L descending, R ascending... Let's define: op2 i dominates op2 j if L_i >= L_j and R_i <= R_j. The Pareto set: after sorting by L descending, keep ops with R strictly less than all previous... The Pareto set could be large (up to M).

Hmm, let's think about it as: For the two-op2 case, the middle is [max(L_i,L_j), min(R_i,R_j)]. In an optimal solution we'd want... hmm.

OK here's another thought. Let's think about the problem from the perspective of "the answer's structure": we cover [1,N]. Consider the leftmost op1 interval's L and the structure. 

Maybe think of it as: we pick a set of op1 intervals whose union, together with wings, covers everything. The union of op1 intervals: let's think of it as covering [a, b] for some a ≤ b possibly multiple components. Since wings cover [1,A] and [B,N], the op1 union only needs to cover [A+1, B-1], but might as well cover more.

Hmm, here's a cleaner idea: Let's think of the solution as: op1 union covers [p, q] (a single interval — we can assume WLOG the used op1 intervals form a chain covering a contiguous range? Not necessarily but for minimality, if they form multiple components, each component covers a sub-range). Actually if the op1 union has multiple components, then the gaps between them must be covered by wings, meaning the wings cover the gaps... but wings are [1,A] and [B,N]. So gaps in the middle (not covered by wings) must not exist. So: op1 components: all gaps between consecutive components must be covered by wings. Since wings are at the ends, only one gap can be in the middle region... hmm, actually let's think: Suppose op1 components C_1 < C_2 < ... < C_t. Gaps: (end of C_i, start of C_{i+1}) for i<t, and also left part [1, start of C_1) and right part (end of C_t, N]. The wings cover [1,A] and [B,N]. So [1, start(C_1)) must be ⊆ [1,A] i.e. A ≥ start(C_1) - 1, and all internal gaps must be covered by [1,A] or [B,N] — an internal gap is a range of positions; since [1,A] is a prefix, only the gap immediately after... hmm, the gaps could all be covered if e.g. A covers gap 1 and B covers gap 2, etc. Actually a gap could be covered by both prefix and suffix only if it contains positions ≤ A and ≥ B. Complex but let's not worry.

I think the case analysis (∅, {i}, {i,j}) is right, and we need efficient minimal-cover computations. Let's think about how to compute minimal cover of [a,b] for many (a,b) pairs efficiently in Python.

Hmm, let me think about the problem size: M ≤ 2e5, N ≤ 1e6. Case B has O(M^2) pairs — too many. So we need something smarter for case B.

Let's think about case B: two op2's i and j, middle = [max(L_i,L_j), min(R_i,R_j)], and we need to cover it with op1's (excluding i and j, but excluding matters little — we'll handle).

Hmm, note that the middle region is the intersection of the two intervals. Note that if i and j don't overlap, middle is empty → cost 2. So case B with cost 2 exists iff there are two ops i,j with (L_i ≥ ... ) hmm: middle empty means max(L_i,L_j) > min(R_i,R_j). 

So the interesting case B: cost 2 when there exist two ops whose intervals are disjoint (i.e., R_i < L_j or R_j < L_i): then op2_i covers [1,L_i-1]∪[R_i+1,N] and op2_j covers [1,L_j-1]∪[R_j+1,N]... wait let's check: if R_i < L_j, then op2_i covers [1,L_i-1] and [R_i+1,N]; op2_j covers [1,L_j-1] ⊇ [L_i, R_i] since L_j - 1 ≥ R_i. So together they cover [1, max(L_i-1, L_j-1)] ∪ [min(R_i+1,R_j+1), N] = [1, L_j - 1] ∪ [R_i+1, N] = everything if L_j - 1 ≥ R_i, i.e., L_j > R_i. Yes! So cost 2 iff there exist two disjoint intervals among the ops (or one op1 full-range gives cost 1, etc.).

OK so the problem is a real optimization. Let me think about the intended solution more.

Let me reconsider: maybe the intended solution is: 

Since order doesn't matter and the answer is min set cover... Let me look at the samples:

Sample 1: N=5, ops: [2,4],[3,5],[1,4],[2,5]. Answer 2: op2 on [2,4] (covers 1,5), op1 on [1,4] (covers 1-4). Union = all. Cost 2.

Sample 2: N=5, ops [1,3],[1,5],[2,4],[3,5]. Answer 1 with op1 on [1,5] (op 2).

Sample 3: N=5, ops [1,3],[2,5]. Answer 2, both op1.

Sample 4: N=5, ops [1,3],[2,4]. Answer -1. Indeed: can't cover 4 or 5. Position 5: needs op1 with R=5 or op2 with R ≤ 4. Neither. So -1.

So feasibility: every position must be coverable. Position p is coverable iff exists op with (op1 and L ≤ p ≤ R) or (op2 and p < L or p > R).

Hmm OK. Let me think about the algorithmic approach with an efficient minimal-interval-cover structure.

Plan: Use the "greedy cover" with binary lifting but avoid O(N log N) memory. Alternatively, note that in the greedy cover from position p, we jump to f(p)+1 where f(p) = max R over intervals with L ≤ p. The number of jumps to go from 1 to > N is at most M. And the sequence of positions is increasing. Hmm.

Alternative: think of the minimal cover of [a,b] as a shortest path in a DAG: nodes = positions, edges from p to f(p)+1... no wait, the greedy from a is optimal, but with "excluding op i" the function changes.

Hmm, let's think about whether we can restrict the candidates in case A and case B, reducing to O(1) or O(log M) candidates.

Case A(i): 1 + cover(L_i, R_i) excluding i. 

Hmm. Think about it: we're using op i as op2 to cover the wings, and then we need to cover [L_i, R_i] with op1's. 

Observation: In an optimal solution of case A, consider the op1 ops used. Hmm.

Let's think about the total structure differently: Let's define the solution as covering [1,N]. Let's think about the "op1 intervals" used and the "op2" used. The op2 used covers wings [1,A] and [B,N] with A = L-1, B = R+1. Then op1's cover [A+1, B-1] = [L, R].

Hmm, here's an idea: combine case A into a general "greedy from both ends"? 

Alternatively, think about the problem as: min cost = min over K such that... 

Let me think about a different decomposition: think of the positions as a line. Each op covers a set. We want min number of sets covering the line. Equivalent to "minimum clique cover"? no.

Let me think about a DP over sorted positions with states = (left frontier, right frontier)? Because op1 intervals are contiguous and op2 are wings, maybe we can do a DP where we process from left to right, deciding coverage incrementally, and op2's are handled by noting they cover the leftmost part and rightmost part.

Hmm, here's a cleaner idea. Let's think about the final solution's structure:

- Let the op2 ops used be at most 2, and they cover prefix [1,A] and suffix [B,N] (A ≥ 0, B ≤ N+1).
- The op1 ops used must cover [A+1, B-1].

Given A and B (with A < B-1 possibly), minimal number of op1 ops to cover [A+1, B-1] = c(A+1, B-1).

So total = c(A+1, B-1) + (number of op2 used). And the op2 set must have max L = A+1 and min R = B-1 (or the op2's used give A, B). 

Hmm, so we want: min over (A,B) of [wings(A,B) + c(A+1,B-1)] where wings(A,B) ∈ {0,1,2} is the min number of op2 ops achieving prefix ≥ A and suffix ≥ B. Specifically:
- wings = 0 if A = 0 and B = N+1.
- wings = 1 if there's an op with L-1 ≥ A and R+1 ≤ B (i.e., L ≥ A+1 and R ≤ B-1).
- wings = 2 if there are two ops (i,j) with max(L) ≥ A+1 and min(R) ≤ B-1.

And c(A+1, B-1) = minimal op1 cover.

Note that increasing A or B... wait, we want A large and B small to shrink the middle, but that costs more wings. Hmm, but note: c is monotone: covering a larger region needs ≥ ops. So there's a tradeoff.

But here's the thing: A is determined by max L over op2 ops used; B by min R. So the relevant (A,B) pairs: A+1 = L of some op, B-1 = R of some op (or 0 / N+1).

Let's simplify: The candidate pairs: (A,B) where A = L_i - 1 for some i, B = R_j + 1 for some j (or defaults). And wings cost: 1 if single op i has L_i = A+1 and R_i = B-1... Actually more precisely: with one op i, A = L_i - 1, B = R_i + 1 — the pair is determined. With two ops i,j: A = max(L_i,L_j)-1, B = min(R_i,R_j)+1.

So the candidate (A+1, B-1) pairs in case B: (max(L_i,L_j), min(R_i,R_j)) over pairs. O(M^2) pairs — too many, but maybe we can restrict: For the middle [a,b] = [max L, min R], we want to minimize wings + c(a,b). Since c is what it is, and for a given middle region, we want the smallest max-L and largest min-R... but that shrinks the region. Hmm, we want to consider all "maximal" regions in a sense.

Alternatively note: for a fixed middle region [a,b], the requirement is: exists op with L ≥ a... hmm wait: we need max(L_i,L_j) = a exactly? No — we need the wings to cover [1,a-1] and [b+1,N] and the middle [a,b] to be covered by op1. If wings cover more (i.e., A ≥ a-1 with A larger meaning prefix covers [1,A] with A ≥ a-1 — that's fine, it only helps). Hmm, but A is max L over op2's used, and if A > a-1 then the middle is smaller, which is fine (we just need the middle covered).

Let me restate cleanly: We choose a set S2 of op2 ops and S1 of op1 ops. Coverage = [1, A] ∪ [B, N] ∪ (∪ S1 intervals) where A = max L - 1, B = min R + 1 over S2. Condition: [1,N] covered. Equivalent: every position not covered by wings is covered by an S1 interval.

To minimize |S1| + |S2|, and |S2| ≤ 2.

Now: for a candidate (A, B) [prefix level and suffix level], the minimal |S2| to achieve prefix ≥ A+1 and suffix ≥ B-1... let me define: we need wings to cover [1,A] and [B,N]. Using op2 i covers [1,L_i-1] ∪ [R_i+1,N]. So:

- If we use only op2 i: need L_i - 1 ≥ A and R_i + 1 ≤ B, i.e., L_i ≥ A+1, R_i ≤ B-1.
- If we use ops i,j: need max(L_i,L_j) ≥ A+1 and min(R_i,R_j) ≤ B-1.

And |S1| = minimal op1 cover of [A+1, B-1] = c(A+1, B-1).

Now, note c is monotone non-decreasing as the region grows. So for fixed wing-cost, we want the smallest region, i.e., largest A and smallest B subject to constraints. Hmm, but the constraint for wing cost 1 with op i is L_i ≥ A+1 and R_i ≤ B-1; making A bigger requires bigger L_i... Since A+1 = the middle's left end, and R_i ≤ B - 1 = middle's right end.

Let me just think of it as: choose op i (for wing cost 1) → region [L_i, R_i] (we can use the actual L_i, R_i as the boundary; using a smaller region would require A = L_i - 2 maybe but that doesn't help since the op2 covers [1, L_i-1] anyway — right! The op2 i covers exactly [1,L_i-1] and [R_i+1,N], so the region that must be covered by op1 is exactly [L_i, R_i]. Using A = L_i - 1 and B = R_i + 1 is exactly the coverage. So case A(i): 1 + c_{-i}(L_i, R_i) where c excludes op i.

For wing cost 2 with ops i,j: the union of wings covers [1, max L - 1] ∪ [min R + 1, N], so the middle is [max L, min R] and op1 must cover it, excluding i and j.

OK so I need to handle these efficiently. Let's think about how to compute minimal interval covers fast.

Idea for computing minimal cover counts: Let's precompute the greedy "jump" structure using a different representation. Since positions go up to 1e6 and M up to 2e5:

f(p) = max{R_j : L_j ≤ p}. This is a step function computed by sorting ops by L and taking prefix maxima. Then f(p) is non-decreasing in p.

Greedy from a: p = a, count = 0; while p ≤ b: p = f(p) + 1, count++.

To answer many queries (a,b) quickly, binary lifting: up[k][p]. Memory: (N+2) * log(N) ints — too much for Python (1e6 * 20 = 2e7). Too slow/memory heavy.

Alternative: Note that the number of distinct "frontier" values in a greedy chain is at most M+1. Hmm.

Alternative approach: we can note that the greedy cover of [a,b] can be computed via a different method: For a query (a,b), minimal cover = ? There's a classic technique: define R_max over intervals... Let me think about a "sparse table on the greedy chain". 

Hmm, maybe we can restructure the whole problem to need only O(log M) cover computations. Let's think harder.

Let's think about the answer's structure. We need min total cost. Let's consider:

Option 0: cover [1,N] with op1's only: cost c(1,N).
Option A(i): 1 + c(L_i, R_i) excluding i.
Option B(i,j): 2 + c(max L, min R) excluding i,j.

Now let's think: maybe the minimum over all these is achieved with a small number of candidates due to dominance.

First, let's think about dominance among op2 ops for case A: op2 i vs op2 k. For case A(i) cost = 1 + c_{-i}(L_i,R_i). If interval_i ⊆ interval_k... then region for i is smaller, likely cheaper. Hmm.

Alternatively, think about the total problem in a smarter way:

Let's think about the "left part" and "right part" separately. Hmm.

New idea: Let's think about the problem as follows. The final coverage must include position 1 and position N. Position 1 needs: op1 with L=1, or op2 with L ≥ 2. Position N needs: op1 with R=N, or op2 with R ≤ N-1.

Consider the four combinations:
1. Position 1 covered by op1 (L=1), position N covered by op1 (R=N). Then we need to cover [1,N] using ops.
2. Position 1 by op1 (L=1), position N by op2 (R ≤ N-1).
3. Position 1 by op2 (L ≥ 2), position N by op1 (R = N).
4. Position 1 by op2, position N by op2.

Hmm, this suggests a recursive structure but the ops used for covering 1 also cover other stuff.

Let me think about the structure of a minimal solution:

In case A(i) (single op2 = op i): we need to cover [L_i, R_i] with op1 intervals from other ops. Note that any op1 interval used must be... hmm.

Hmm, let me think about the problem from the "interval covering" theory viewpoint: minimal number of intervals from a set to cover [a,b]. Let's define g(a,b).

Key: For the greedy, from a we jump to f(a)+1 where f(a) = max{R : L ≤ a}. So g(a,b) is determined by the chain a → f(a)+1 → f(f(a)+1)+1 → ... 

Let's define the chain starting at position p: p_0 = p, p_{k+1} = f(p_k)+1. Then g(a,b) = min{k : p_k > b}.

The chain from 1: this is the greedy minimal cover of [1,∞). And any other chain from a is a "sub-chain" in the sense that if a' ≥ a then chain from a' is ≥ chain from a pointwise. Actually f is monotone, so p^{a'}_k ≥ p^a_k if a' ≥ a.

For a query g(a,b), we can't just use the chain from 1.

Hmm. But maybe we can precompute the chain from every position? The chain from position p: p → f(p)+1. Note that if p is such that f(p) = f(p') then they merge. So the set of distinct chain positions is limited. Let's think: define the "reachable frontiers". For p from 1 to N, chain(p) — many p share the same chain behavior? Not exactly, but the chain from p hits certain positions.

Alternatively, use the following: minimal cover of [a,b]: Let's define D(p) = min steps for chain starting at p to exceed N (or to reach > some target). Hmm, depends on target.

Alternative approach: offline processing. We have queries (a,b) — potentially many. Let's think about the total number of queries we need: case A: M queries; case B: potentially many but maybe we can reduce.

Hmm, let's think about case B reduction. In case B(i,j), the region is [max(L_i,L_j), min(R_i,R_j)]. Let's think about what's the best choice. 

Let's think about it as: we need wings covering the two ends. Let's consider the "left wing op" as the op with the largest L (call it i*), and "right wing op" as the op with the smallest R (call j*). Then using {i*, j*} gives the largest middle reduction. But maybe using different ops gives a better trade-off? Since using {i,j} with max L = a and min R = b: the region [a,b]. For a fixed cost of 2 wings, we want to minimize c(a,b) — smaller region is better (c is monotone). So we want a as large as possible and b as small as possible, i.e., exactly the extremes: a = max_i L_i, b = min_i R_i. But wait — is that valid? If we use ops i*, j*, the region is [max(L_{i*}, L_{j*}), min(R_{i*}, R_{j*})] = [max L over all ops?, ...]. Hmm no: we choose which ops to use as op2. If we use all ops as op2, then A = max L over all, B = min R over all, and the region is [maxL, minR] which is the smallest possible region — but we'd pay M as wings. With at most 2 ops, we pay 2. And using i* (max L) and j* (min R) — if i* ≠ j*, region = [max L, min R]. If i* = j*, region = [L_{i*}, R_{i*}].

Wait, careful: if we use only op i*, then region = [L_{i*}, R_{i*}] = [max L, R_{i*}], which might be larger than [maxL, minR]. Using two ops i*, j* gives region [max L, min R] which is ⊆ [L_{i*}, R_{i*}]. So indeed for wing cost 2, the optimal is to use the op with max L and the op with min R (they might coincide, in which case cost is 1).

So case B reduces to a single candidate pair (with cost 2), plus case A over all i (cost 1 each), plus case 0.

Hold on, is that right? Let's double check the claim that c is monotone in region: c(a,b) ≤ c(a', b') if [a,b] ⊆ [a',b']. Yes: any cover of the bigger region covers the smaller. And with exclusions: in case B(i*,j*) we exclude i*,j* from op1 use; in a hypothetical better solution with ops i,j (i≠i*), region [max(L_i,L_j), min(R_i,R_j)] ⊇ [max L, min R], so c without excluding is ≥ ... but the exclusions differ, so monotonicity isn't strictly guaranteed. Hmm. Let's be careful: exclusion could make a smaller region more expensive. E.g., region [a,b] small but the covering op is excluded → cost large.

Hmm. So we need to be careful. Let's reconsider: In case B with ops {i,j}: cost = 2 + c_{-i,-j}(max(L_i,L_j), min(R_i,R_j)). 

The best we can hope: choose i,j to minimize. Since the region shrinks as we choose ops with larger max L and smaller min R, but exclusions grow...

Let's think about the exclusion issue: if op k is excluded but op k's interval would be used in the cover, we need an alternative. Typically, for the minimal cover of region [a,b], the ops used are: greedy. Hmm.

Let me think about a cleaner formulation: 

Total answer = min over the three cases. Let's handle:

Case 0: greedy cover [1,N] with all ops as op1 (cost c0). If infeasible, then... hmm, feasibility overall: if there's no solution at all, output -1. Feasibility check: for each position p, exists op covering p (as op1 or op2). Actually feasibility: the maximum coverage using all ops: each op used in its best type? Hmm, careful: we could use op i as op1 or op2, but each op only once. But for feasibility (is any solution possible), we can relax: allow each op to be used as both types (that's an over-approximation; but actually if we can cover with the relaxation, can we always achieve with distinct ops? Yes: take the solution set from the relaxation; each op used at most once... hmm, in the relaxation each op could be used as both op1 and op2 to cover different positions. But then we can just pick one of its uses. Since coverage is monotone, using the op as whichever type covers at least as much... no! op1 covers [L,R] and op2 covers complement; picking one gives less coverage than the union. Hmm, so the relaxation isn't obviously valid.

Better feasibility check: A position p is "uncoverable" if no op covers it in either type: op1 covers p iff L_i ≤ p ≤ R_i; op2 covers p iff p < L_i or p > R_i. So op i covers p in one of the types unless (L_i > p or R_i < p) is false... i.e., unless p ∉ [L_i,R_i] is false AND ... let's redo: op i fails to cover p iff (p ∉ [L_i,R_i]) and (p ∈ [L_i,R_i])? No: op1 covers p iff p ∈ [L_i,R_i]. op2 covers p iff p ∉ [L_i,R_i]. So every op covers every position in exactly one of the two types! So if we could use each op as either type freely, everything would be covered! So feasibility is trivially always YES?!

Wait, that can't be right — sample 4 says -1. Let me recheck: op i covers p with op1 iff L_i ≤ p ≤ R_i; with op2 iff NOT (L_i ≤ p ≤ R_i). So indeed each op covers each position in exactly one type. Then using all ops as op1 on [1,3] and [2,4] in sample 4 — position 5 is not covered by op1 [1,3] nor [2,4], but as op2 they'd cover 5. But we can only choose one type per op. Right — the choice is per-op, and we need all positions covered. With ops [1,3] and [2,4]: if op1 is chosen for both, positions 4,5 uncovered. If op2 for op1 ([1,3]): covers 4,5. Then op2 ([2,4]) as op1 covers 2,3,4; as op2 covers 1,5. Union with [1,3]... Let's enumerate: ops i=1 ([1,3]), i=2 ([2,4]).
- both op1: covers {1,2,3} ∪ {2,3,4} = 1-4. 5 uncovered. ✗
- op1 as op1, op2 as op2: {1,2,3} ∪ {1,5} = 1,2,3,5. 4 uncovered ✗.
- op1 as op2, op2 as op1: {4,5} ∪ {2,3,4} = 2,3,4,5. 1 uncovered ✗.
- both op2: {4,5} ∪ {1,5} = 1,4,5. ✗.
So -1. Right, the choice is per-op and fixed. My earlier reasoning was wrong because each op must pick ONE type. OK.

So feasibility: choose type t_i ∈ {1,2} for each op i (or 0 = unused), such that ∪ covers [1,N]. Minimize number of ops with t_i ≠ 0.

OK so now: position p is covered by op i iff (t_i = 1 and p ∈ [L_i,R_i]) or (t_i = 2 and p ∉ [L_i,R_i]).

Hmm OK so this is a covering problem where each op has two options. Now, feasibility is not trivial. Let's redo the analysis.

The "at most 2 op2" argument: Let S2 = set of ops with t=2. A = max L over S2 - 1, B = min R over S2 + 1. Coverage from S2 = [1,A] ∪ [B,N]. Then S1 (ops with t=1) must cover [A+1, B-1]. Reducing S2 to ≤2 ops preserving A and B: we need the op achieving max L and the op achieving min R. So yes, S2 can be reduced to 1 or 2 ops. But careful: in the original solution, other ops might be needed as op1 anyway. Reducing S2 doesn't remove any op1 assignments — the other ops keep their types. And [A+1,B-1] still needs covering by op1 ops which are still there. So yes, cost only decreases. Great, so the case analysis holds:

Answer = min over:
- S2 = ∅: cost = minimal op1 cover of [1,N].
- S2 = {i}: 1 + minimal cover of [L_i, R_i] using ops j ≠ i as op1.
- S2 = {i,j}: 2 + minimal cover of [max(L_i,L_j), min(R_i,R_j)] using ops ≠ i,j as op1.

And if all infeasible → -1.

Hmm wait, one more subtlety in case S2={i}: A = L_i - 1, B = R_i + 1. Middle = [L_i, R_i]. Right.

Now the challenge: computing these efficiently.

Let's think about the minimal cover function. Let me define for a set of available ops (all except a few excluded) the minimal number of intervals to cover [a,b].

Let's first think about the general problem: min intervals to cover [a,b] from a set S of intervals (each usable once, but repeats don't help). Greedy: sort by L; standard.

Now: how many queries do we need? Case A: M queries (a=L_i, b=R_i, exclude i). Case B: O(M^2) — need reduction.

Let's think about case B more. Claim: it suffices to consider i = argmax L, j = argmin R? Let's think about whether excluding matters.

Suppose optimal case B uses ops i,j. Let a = max(L_i,L_j), b = min(R_i,R_j). Let I* = argmax over all ops of L, J* = argmin over all ops of R. Then a ≤ L_{I*} and b ≥ R_{J*}. So region [a,b] ⊇ [L_{I*}, R_{J*}]... wait, [a,b] contains [L_{I*}, R_{J*}]? We need a ≤ L_{I*} and b ≥ R_{J*}: yes. So region for {i,j} ⊇ region for {I*,J*} (assuming L_{I*} ≤ R_{J*}, else region empty).

Hmm so using {I*, J*} gives a smaller (or equal) region. But the exclusions are {I*,J*} instead of {i,j}. If the optimal cover of [a,b] uses I* or J*... then swapping exclusions could increase cost. Hmm.

Let's think about whether the minimal cover of the smaller region [L_{I*}, R_{J*}] can be done with ops other than I*, J* cheaply. Hmm, in the worst case the only ops covering the region are I* and J*.

Alternatively: consider that if we exclude I* and J*, and the cover needs them, then we could instead use S2 = {I*} alone or {J*} alone (case A) — since if op I* is needed as op1 for covering, maybe using it as op1 (case 0 or case A) is better.

Hmm, this is getting complicated. Let me think about a cleaner overall approach.

Alternative approach: Let's think about the problem as a "two-ended greedy" or as a shortest path with a small state space.

Let me think about the problem in terms of: we must cover [1,N]. The ops are divided: op1 intervals and op2 wings. Let's think about the solution structure: 

Let's define the solution's op1 intervals union: U. Then [1,N] \ U must be covered by wings: [1,N] \ U ⊆ [1,A] ∪ [B,N].

Hmm. Let's think about a DP from left to right where we track the rightmost covered position, and handle op2 at the right end. Since op2 covers the prefix and suffix, and only ≤2 op2's are used...

Alternative plan: Just accept case A with M queries and case B with the single candidate pair (I*, J*) plus maybe handle corner cases. Let's test this hypothesis on samples.

Sample 1: N=5, ops: 1:[2,4], 2:[3,5], 3:[1,4], 4:[2,5].
- Case 0: cover [1,5] with op1's: greedy: f(1) = max R with L ≤ 1 = R_3 = 4. So p=1→5. f(5) = max R with L ≤ 5 = 5 (op2 or op4). p=5→6 > 5. So c0 = 2. Ops used: op3 ([1,4]) and one of op2/op4. So cost 2 already.
- Answer 2. OK.

Sample 3: N=5, ops [1,3],[2,5]. Case 0: f(1)=3 → p=4; f(4) = max R with L≤4 = max(3,5) = 5 → p=6>5. So 2 ops: both. c0=2. ✓.

Sample 4: -1. Case 0: f(1) = max(3,4) = 4 → p=5; f(5) = max R with L ≤ 5 = 4 < 5 → infeasible. Case A(1): cover [1,3] excluding op1: available op2 = [2,4] as op1: f(1) with L≤1: none → infeasible. Case A(2): cover [2,4] excluding op2: op1 [1,3]: f(2) = 3 → p=4; f(4) = 3 < 4 infeasible. Case B: only 2 ops, region [max L, min R] = [2,3], excluding both → no ops → infeasible. So -1 ✓.

Now, let's think about the exclusion problem more carefully, and how to compute minimal covers efficiently for M queries.

Hmm, M = 2e5 queries each needing a minimal interval cover computation... Each greedy computation could take O(number of ops) time → 2e5 * 2e5 = too slow.

We need an efficient method. Let's think about the structure of the greedy chain.

Let's define f(p) = max{R_j : L_j ≤ p} (0 if none). Then greedy from a: chain a → f(a)+1 → ...

For queries [a_i, b_i] = [L_i, R_i] (case A), with exclusion of op i.

Exclusion: f_{-i}(p) = max{R_j : L_j ≤ p, j ≠ i}. So f_{-i}(p) = f(p) unless the unique maximizer is i (i.e., R_i = f(p) and L_i ≤ p and no other op has R = f(p) with L ≤ p). Then f_{-i}(p) = second max.

Hmm, we could handle: define g(p) = max{R_j : L_j ≤ p} and h(p) = max{R_j : L_j ≤ p, R_j < g(p)}... this is getting complicated but maybe manageable.

Alternatively — big realization: maybe we don't need to exclude! Let's think: in case A(i), the region to cover is [L_i, R_i] and op i is used as op2. Could op i also be counted as op1? No, each op used once. But here's a thought: if the minimal cover of [L_i, R_i] uses op i, we can just... hmm. Note that if op i is used as op1 in the cover of [L_i,R_i], then the total would be: op i as op1 covers [L_i,R_i], and then we need wings for [1,N] \ [L_i,R_i]. That's a different case.

Hmm, but here's the thing: maybe we can avoid the exclusion by considering that including op i in the op1 set can only reduce c by at most 1, and we compare against other cases. Let's think: is it possible that c(L_i,R_i) using all ops (including i) is strictly less than c_{-i}(L_i,R_i)? Yes, e.g., if op i = [L_i,R_i] exactly and it's the only op covering that region. Then c = 1 but c_{-i} = ∞. So we can't just ignore exclusion. But maybe we can bound: the answer candidate 1 + c(L_i,R_i) with i included — is that ever optimal? If the cover of [L_i, R_i] uses op i as op1, then op i as op1 covers [L_i,R_i] and as op2 covers wings; can't do both. So we must exclude. Hmm.

OK so we need to handle exclusion. Let's think about how many exclusions really matter.

Alternatively, here's another thought: let's reformulate case A(i) as: cover [L_i, R_i] with op1 ops excluding i. Note that ops j with L_j ≥ L_i and R_j ≤ R_i are "inside" and can't extend beyond the region but can cover interior. Ops j with L_j < L_i or R_j > R_i can extend.

Hmm, what if we think of the problem as: minimal number of intervals to cover [a,b] where we can use any op except op i. 

Let me think about an efficient data structure. Since we need this for M queries, maybe there's a way to compute all of them with a shared structure.

Alternative idea: think of the problem as a shortest path where we go from left to right. Let's define the greedy chain from position p for the "all ops" case: chain(p). For the queries, we need chains excluding one op.

Hmm, let me think about the structure differently. Let's think about which ops are relevant.

Actually, maybe let's think about the problem from the perspective of the answer's cost being at most 2 + (cost of case 0)... no.

Let me reconsider. Perhaps there's a neat solution:

Observation: In the optimal solution, consider the ops as op1 (intervals) and op2 (wings). Let's think about the "leftmost" op1 interval used and the "rightmost". Hmm.

Let me think about a cleaner algorithm: 

Think of the coverage as follows: we need to cover [1,N]. Let's consider the position of the "boundary" between left-covered and right-covered parts... 

Hmm, let me think about the following approach: 

Since op2 covers wings, let's consider the "last op2 on the left" and "first op2 on the right". Alternatively:

Let's define the problem as: choose a "split" structure. Hmm.

New idea: let's think about the minimum number of ops needed = K, and think about a greedy/DP over positions with the following state: after processing, the covered prefix is [1, p]. Hmm, but op2 covers suffix too, which is like "the suffix will be covered later".

Let me think about this alternative formulation: The solution consists of a set of intervals (from op1's) and wings (from op2's). Think of the line as a sequence. The union must be [1,N]. 

Let's think about the "components" of the covered set: the covered set is [1,N]. Since wings are at the ends and op1 intervals are inside, the structure is: prefix [1,A], some intervals, suffix [B,N].

Let me think about a DP where we process positions left to right and maintain the rightmost covered position, and at the end we handle the suffix. Actually the standard minimal interval cover DP: dp[p] = min ops to cover [1,p] using intervals; dp[p+1] = min over intervals ending ≥ p+... This is O(N + M log M) or so with the standard technique. But we also need to handle the "op2" wings which affect the left end (A) and the right end (B).

Hmm! Here's a cleaner idea: 

Let's define the DP for covering [a, b] from left to right where a is the start (given by wings) and b = N (right end covered by wings, B). Actually since we consider at most 2 op2 ops, and the middle region is [A+1, B-1], we need min interval cover of [A+1, B-1].

Let me think about precomputing a "jump" structure that answers "min number of intervals to cover [a,b]" for arbitrary (a,b) in O(log) or O(1) with O(M log M) memory.

Classic technique: Let's define for each position p, Rmax(p) = max{R : L ≤ p}. Greedy chain. To answer queries about chains from arbitrary a, we can use the following: the chain from a: first step to Rmax(a)+1. Note that Rmax(a) for a in a "block" is constant. Hmm.

Alternative: think of the interval graph. Covering [a,b] with min intervals: There's a classical approach using a "doubling" on the functional graph p → Rmax(p)+1, but memory is the issue.

But note: the number of distinct values of Rmax(p) is at most M+1 (changes only at L values). Also, the chain positions are of the form (some R_j) + 1. So chain positions are limited to {R_j + 1} ∪ {a}. So we can compress: consider the set of "important" positions: all R_j+1 (≤ M distinct values), plus the query start positions.

Hmm, let me think about the doubling with compression: positions that matter as chain states: the possible values are R_j+1 for j, and the starting position a. So we can define the functional graph on the set S = {R_j + 1} ∪ {1, ..., } hmm, but a is arbitrary (L_i, 1, etc.). We could include all L_i and all R_i+1 → 2M distinct positions ≈ 4e5. Then the chain from any position p: first jump to Rmax(p)+1 ∈ S. Then subsequent jumps stay in S. So define the functional graph on S (size ≤ 2e5+... let's say ≤ M values R_j+1 plus we need L values as starts). Then binary lifting on |S| ≤ 2e5 nodes with log ≈ 18 → 3.6e6 entries. In Python that's heavy but maybe feasible with arrays (numpy?). Hmm.

But the exclusion of ops makes f depend on the excluded op → different functional graph per excluded op. That's a problem for binary lifting.

Let me think about the exclusion differently. 

Alternative approach for case A(i): 1 + min cover of [L_i, R_i] excluding op i.

Hmm, what if instead we think about it as: total solution where op i is op2 and the rest cover [L_i, R_i]. Equivalently: we want to cover [1, R_i] ∪ ... hmm.

Let me think about combining case A into a different global structure: 

Case A(i): op i is op2, so [1, L_i - 1] and [R_i + 1, N] are covered. The rest [L_i, R_i] covered by op1's. Note: any op1 interval [L_j, R_j] used must intersect [L_i, R_i] to be useful (else useless). Hmm.

Alternatively: think about the union: [1, L_i-1] ∪ (op1 intervals) ∪ [R_i+1, N] = [1,N]. This is equivalent to: the op1 intervals ∪ [L_i, R_i] = [1,N]... no wait, it's equivalent to op1 intervals covering [L_i, R_i] — but actually the op1 intervals could cover parts outside [L_i,R_i] which is fine. The condition is: [L_i, R_i] ⊆ ∪ op1 intervals.

Hmm, alternatively: [1,N] = [1,L_i-1] ∪ [R_i+1,N] ∪ (∪ op1 intervals) iff (∪ op1 intervals) ∪ [L_i,R_i] = [1,N] and each op1 interval is used... The condition "[L_i,R_i] ⊆ ∪ op1 intervals" is what matters.

Hmm, here's an idea to avoid exclusion: Note that if op i is used in the op1 cover of [L_i, R_i], then... Consider the alternative: don't use op i as op2, i.e., case 0 or case B. Hmm.

Let's think about the magnitude: maybe we can show that the exclusion issue is minor: the optimal case A(i) value: 1 + c_{-i}(L_i, R_i) ≥ 1 + c(L_i,R_i) and if c(L_i,R_i) uses op i then c_{-i} ≥ c - something? Not necessarily.

OK let me think about a completely different, possibly simpler, algorithm.

Think about it as: we need to cover [1,N]. Let's think about the greedy from the left: we need to cover position 1. Options: op1 with L=1, or op2 with L ≥ 2. Similarly for other positions.

Hmm, what about thinking of the problem as a 2-SAT-ish or as a small case analysis on the answer size? Let's think about the possible answers: 1, 2, 3, ..., large.

Alternatively, think about the problem as: minimize K. Let's think about the structure: the covered set from op1's is U = ∪[L_j,R_j]. The wings add [1,A] and [B,N]. 

Let's think about "how many op2's do we really need"? If we need op2's at all, we need at most 2, and the optimal choice: one op2 with large L, one op2 with small R. But as noted, exclusion issues.

Let me think about the following cleaner idea: think of the problem as covering [1,N] where we choose a "left op2" and a "right op2" possibly the same, and then cover the middle. Let's think about the greedy solution for the middle: the middle region is [a, b] with a = L of left op2 and b = R of right op2.

Hmm, let me think about the problem from the perspective of: what if we simply consider all ops as potential op1 (case 0) and consider case A for each i with an efficient method, and case B for the best candidate pairs. Let's estimate the work for case A: M queries, each "min intervals to cover [a,b] excluding op i".

Idea: use a different formulation for min interval cover queries with a segment tree / sparse table for "jump" and handle exclusion by noting that the greedy chain excluding op i differs from the greedy chain including op i only in the step where op i is the unique maximizer. Hmm, we could compute: chain from a: steps. When we exclude op i, the chain might be longer or infeasible.

Alternatively: note that excluding op i from the cover of [L_i, R_i]: op i = [L_i, R_i] exactly matches the region. So op i's interval is exactly the region; it would be chosen as the "max R" only if... f(L_i) ≥ R_i iff some op has L ≤ L_i and R ≥ R_i. Since L_i is the region start, ops with L_j ≤ L_i and R_j ≥ R_i would be dominating. Hmm.

Let me think about the specific structure of case A queries: region = [L_i, R_i] where the excluded op is exactly this interval. So when computing the greedy from L_i: f(L_i) = max{R_j : L_j ≤ L_i}. If op i were allowed, R_i would be included. Is R_i ≥ f(L_i)? Not necessarily: there might be an op j with L_j ≤ L_i and R_j > R_i. In that case f(L_i) ≥ R_i, so excluding op i doesn't change f(L_i) unless op i is the unique maximizer, i.e., R_i > R_j for all j with L_j ≤ L_i... wait, op i has L_i ≤ L_i so it's a candidate. f(L_i) = max(R_i, max{R_j : L_j ≤ L_i, j≠i}).

Case: if some j≠i with L_j ≤ L_i and R_j ≥ R_i, then f_{-i}(L_i) = f(L_i) and the first greedy step is the same. Then we continue from f(L_i)+1 ≥ R_i+1 > R_i = b → done in 1 step. So c_{-i} = 1 if there's an op j ≠ i with L_j ≤ L_i ≤ R_j... hmm, need L_j ≤ L_i and R_j ≥ R_i, i.e., op j's interval contains region_i. So if another op's interval contains [L_i, R_i], then case A(i) gives cost 2.

That's a nice special case. In general, the greedy chain: hmm.

Let me think about the general min-cover query algorithm with a "sparse table" but handle exclusions approximately and then verify? Hmm, risky.

Let me step back and think about whether there's a fundamentally simpler solution. Let me search my memory: This problem might be AtCoder "ABC 316 F"? Hmm. Or "ARC 158 D"? Let me think about the structure: N up to 1e6, M up to 2e5. Answer min ops. Hmm.

Actually, maybe the intended solution: think about it as each operation independently: op i covers set c_i^1 or c_i^2. We want min subset covering [1,N]. Since op1 covers an interval and op2 covers a co-interval, I think the intended solution is exactly the case analysis I derived, with clever handling.

Let me think about the "middle" cover problem in a smarter way.

Let's define the problem: given intervals, find min number covering [a,b]. 

Let's think about the following: Let's define for each position p, best[p] = max{R_j : L_j ≤ p} (prefix max). Then greedy from a: p_1 = best[a]+1, etc.

For a query (a,b): the answer is the number of steps until exceeding b.

Now, here's a nice trick: The greedy chain from a: p_0 = a, p_{k+1} = best[p_k] + 1. Note that if a ≤ a', then p_k(a) ≤ p_k(a'). So the chain from a is "dominated" by chain from a'.

For case A queries: a = L_i, b = R_i. Interesting: the region is exactly op i's interval.

Hmm, let me think about a "two-pointer"/offline approach: sort queries by a, process... but b varies too.

Alternatively: think about the number of steps as a function. Hmm.

Let me think about the total complexity differently: maybe we can compute the answer using a different characterization that avoids per-query greedy.

Let's think about the problem as follows. The final coverage must be [1,N]. Let's think about which ops are "used". 

Hmm, let me think about the structure of the optimal solution once more:

We have op2 ops covering wings, op1 covering middle. Let's think about the op1 cover of [A+1, B-1] — a contiguous interval. The greedy solution: intervals sorted... 

Alternative idea: think about the problem as covering [1,N] and use the following characterization: 

min cost = min over "the middle region [a,b]" of [wings(a,b) + cover(a,b)] where cover(a,b) is min op1 cover of [a,b] and wings(a,b) is min # of op2 ops to cover [1,a-1] ∪ [b+1,N].

Note wings(a,b) ≤ 2. And cover(a,b) uses all ops except those used as op2.

Hmm, let's think about upper bounds: If the answer is large, then... Hmm.

Let's think about the problem in terms of feasibility of small answers first:

Answer 1: exists op with [L,R] = [1,N] as op1.
Answer 2: (a) two op1 intervals covering [1,N]; (b) one op1 + one op2; (c) two op2's covering everything.

Hmm, hard to generalize.

Let me think about the structure of a general optimal solution in terms of the greedy:

Suppose we fix the op2 set (≤ 2 ops). Then the middle must be covered by op1's: this is the standard minimal interval cover problem which greedy solves. The greedy for [a,b] uses intervals in a chain: L_{j_1} ≤ a ≤ R_{j_1} < L_{j_2}... Actually the greedy picks the interval that maximizes R among those starting ≤ current position.

Hmm, let me think about the possibility that the answer is at most O(log) or bounded by small number when feasible... no. Counter: N = 3, ops [1,1],[2,2],[3,3] → answer 3. Or N = 1e6 with M = 2e5 ops covering disjointly... but then some positions uncovered → -1 unless M = N. So if the answer is large, we need many disjoint-ish intervals. Specifically, if the answer is K, then... Let's think: the op1 intervals used cover the middle; they can overlap. The minimum cover could be large only if the intervals are "spread out". So K can be up to M = 2e5.

OK let's think about how to compute min interval cover for a specific query in O(log^2) or so.

Standard approach: sparse table for "jump" via binary lifting on the functional graph p → best[p]+1 restricted to relevant positions. Memory O(N log N) too much, but we can compress positions to the set of "breakpoints" where best[] changes plus query starts. Let's define the set P = {1} ∪ {L_j} ∪ {R_j + 1} ∪ {N+1} sorted, size ≤ 2M+3. For any position p, best[p] is determined; and the greedy chain positions are in P (after the first step). Hmm, and queries start at positions in {L_i} ∪ {1} ⊆ P. So we can do binary lifting on P with size ~4e5 and log ~19 → 7.6e6 entries. Too much for Python memory (as a list of lists of ints: 7.6e6 ints ~ 60MB+ overhead; with numpy int32 → 30MB, feasible-ish but the precompute time: building 19 levels each of 4e5 entries via numpy fancy indexing: fine!).

But the exclusion problem remains: the functional graph changes per excluded op. Hmm.

Let's think about the exclusion problem more. In case A(i), the excluded op i has interval exactly [a,b] = [L_i,R_i] = the query region. In case B(i,j), excluded ops i,j and region [max L, min R] ⊆ both intervals.

Insight: In case A(i), the region is [L_i, R_i]. Consider the greedy chain excluding op i. Since op i's interval is exactly the region [a,b], using it as op1 would cover the region in 1 step. So the chain excluding op i: hmm.

Let's think about the greedy chain from a = L_i, excluding op i. Step 1: p_1 = f_{-i}(a) + 1 where f_{-i}(a) = max{R_j : L_j ≤ a, j ≠ i}.

Note: f_{-i}(a) ≥ ... If p_1 > b = R_i, we're done in 1 step. That means f_{-i}(a) ≥ R_i, i.e., there's another op j≠i with L_j ≤ a, R_j ≥ R_i (contains region_i). 

Otherwise p_1 ≤ R_i, and we continue. Now at p_1 ≤ R_i: f(p_1) = max{R_j : L_j ≤ p_1}. Note that all ops j with L_j ≤ a ≤ p_1 are candidates including i (excluded). Hmm.

Hmm, here's a thought: the greedy chain from a with all ops allowed would be: a → f(a)+1 → ... Since op i is only a candidate for steps where L_i ≤ p, i.e., p ≥ L_i = a, which is always true along the chain (positions increase). So op i is a candidate at every step of the chain! So the exclusion of op i matters at every step where R_i is the unique max. Hmm.

Since R_i = b, and the chain goes from a to > b, at any step p ≤ b, the max R over ops with L ≤ p: if R_i is in the set (L_i = a ≤ p yes), so f(p) ≥ R_i = b > p, so the chain from p would jump to R_i + 1 = b+1 > b, finishing in 1 more step. So with op i included, the greedy from any p ≤ b finishes in one more step. So the chain with op i included: a → (f(a)+1) → then if f(a)+1 > b done (2 steps total), else one more step to b+1. So with op i, cover(a,b) ≤ 2 always. Makes sense (op i alone covers it).

Without op i: we need to cover [a,b] with other intervals. So c_{-i}(a,b) could be large or infeasible.

OK so the exclusion genuinely matters. Hmm.

Let's think about how to compute c_{-i}(L_i, R_i) for all i efficiently.

Alternative approach: think of it as: we need to cover [a,b] with intervals from the set S \ {i}. Equivalently, the "greedy with i removed".

Let me think about the greedy from a: p_1 = f_{-i}(a)+1. f_{-i}(a) = second-best if op i is the unique best.

Hmm, let's think about the following reformulation: We want to cover [a,b] with intervals. Equivalently, we want a chain a = p_0 < p_1 < ... < p_k with p_{t+1} = R_{j_t}+1 where L_{j_t} ≤ p_t and p_k > b.

Alternative: think of "coverage" as: the union of chosen intervals ⊇ [a,b].

Let me think about a different strategy: Let's think about the answer as min over K and check feasibility for a given K? Like a decision problem: can we cover [1,N] with ≤ K ops? Hmm, that's still hard.

Let me think about the problem from the "intended solution" angle again. Given constraints N ≤ 1e6, M ≤ 2e5, maybe the intended solution is O((N+M) log) or O(N + M) or O(M^2 / something). Hmm, M^2 = 4e10, no.

Hmm wait. Let's reconsider the problem. Maybe there's a neat observation I'm missing.

Let's reconsider: op2 covers the complement of [L,R]. Think of op2 as covering [1,L-1] and [R+1,N].

Let's think about the coverage of position 1 and position N:
- Position 1: covered by op1 iff L=1; by op2 iff L ≥ 2.
- Position N: covered by op1 iff R=N; by op2 iff R ≤ N-1.

Case analysis on how 1 and N are covered:
(a) 1 by op1 (some op with L=1), N by op1 (some op with R=N).
(b) 1 by op2 (L ≥ 2), N by op1 (R=N).
(c) 1 by op1 (L=1), N by op2 (R ≤ N-1).
(d) both by op2.

Hmm, this doesn't immediately simplify.

Let me think about the problem as a "covering by intervals" problem with a twist and consider a DP:

Let's define: we need to cover [1,N]. Let's think of the solution as a sequence of "blocks". Hmm.

New idea: think about the problem as follows. The set of positions [1,N]. Consider the sorted ops. Let's think about a greedy that processes the line from left to right, maintaining the frontier, and at the very end uses op2's for the tail... but op2's also cover the head.

Alternatively: Let's think about "the last op2 op" (the one with max L, call it ℓ) and "the first op2 op" (min R, call it r). The middle region is [L_ℓ, R_r]. The middle must be covered by op1's excluding ℓ and r.

Hmm, so: total = |S2| + mincover([L_ℓ, R_r], excluding S2).

Let's think about the min cover of the middle region [a,b] where a = L_ℓ, b = R_r, using ops excluding ℓ and r. 

Hmm, here's an important thought: the ops available for the middle cover are those with L_j ≤ ... well any op. But crucially, for the cover to be efficient, we want ops that span. Let's think about which ops are "usable" for covering [a,b]: intervals with R_j ≥ a (can reach into the region) and L_j ≤ b.

Hmm, let's think about the greedy chain more concretely with the exclusion. Let me define the set of ops available (excluding a small number). The greedy chain from a: p → best[p]+1.

Observation: For the middle region [a,b] = [L_ℓ, R_r], note that op ℓ has L = a, so L_ℓ = a, and op r has R = b, so R_r = b. If ℓ ≠ r: op ℓ is excluded but its L = a. Since we exclude ℓ, best[a] = max{R_j : L_j ≤ a, j ≠ ℓ}.

Hmm, I wonder: maybe we can handle the exclusion by a simple trick: since the excluded ops have intervals that are "aligned" with the region boundaries, maybe the exclusion only affects the first and last steps? Let's check: the chain: p_0 = a, p_1 = best[p_0]+1, ..., p_k > b. At step t, we use op j_t with L_{j_t} ≤ p_t and R_{j_t} = p_{t+1} - 1. Excluded ops: ℓ (interval [a,b], L=a ≤ p_t for all t, R = b) and r (interval [?, b], R = b).

At step t, best[p_t] = max over available. If the chosen op j_t is available (not excluded), fine. Could the greedy with all ops choose ℓ or r? ℓ has R = b, so best[p_t] ≥ b would finish the chain in one step (p_{t+1} = b+1 > b). Similarly r has R = b. So both ℓ and r would finish the chain in one step if chosen. So: the greedy chain excluding ℓ and r: at each step t < k, the max R among available ops: if it equals b then we finish in one step. The only ops with R = b could be ℓ, r, or others. So if there's another op with R = b (not excluded), the chain would be short.

So the chain with exclusions: steps 0..k-1 use ops j_t with R_{j_t} < b (or = b at the last step). Hmm, so actually the greedy chain "with all ops" would be: a → (f(a)+1) → ... where at the point p, f(p) ≥ b if any op with L ≤ p has R ≥ b. Excluding ℓ and r doesn't change f(p) unless ℓ or r is the unique argmax. Since L_ℓ = a ≤ p and R_ℓ = b: ℓ is a candidate at every step. Similarly r: L_r ≤ p? Not necessarily (L_r could be > a). Hmm.

Let's define: F(p) = max{R_j : L_j ≤ p} over all ops. Then f_{-ℓ,-r}(p) = F(p) if there's an op achieving F(p) other than ℓ,r; else the second max.

So the chain excluding ℓ,r differs from the chain including them. If F(p) = b at some step, then with all ops we'd finish; excluding might not.

Hmm, this is getting complicated but let's think about whether we can bound the difference. Let me think about the total structure:

Since ℓ and r both have "R = b" only for... no, R_ℓ = b by definition (b = R_r where r is min R; and a = L_ℓ where ℓ is max L). Wait I set b = R_r, so R_r = b. And R_ℓ =? ℓ is the max-L op; its R is arbitrary.

Let me redo: ℓ = argmax L, r = argmin R. Region [a,b] = [L_ℓ, R_r] = [a, b] where a = L_ℓ, b = R_r. Note R_ℓ ≥ ? and L_r ≤ ?. Since a ≤ b required for nonempty region.

Op ℓ: interval [a, R_ℓ]. Op r: interval [L_r, b].

Hmm OK. Let's think about the greedy chain for the middle region excluding ℓ and r:

At position p in [a, b]: available ops = all except ℓ, r. best = max{R_j : L_j ≤ p}.

Hmm, I realize maybe I should consider a slightly different approach: maybe just consider that the answer is min over:
1. cover [1,N] with op1 only (greedy).
2. For each op i used as op2: 1 + cover([L_i, R_i]) excluding i.
3. For the specific pair (argmax L, argmin R) as op2's: 2 + cover([L_{ℓ}, R_r]) excluding them.
4. Maybe also pairs (i, r) for various i and (ℓ, j)? Hmm.

But the exclusion issue... Let's think about whether case 3's pair choice matters. Suppose optimal case B uses ops i,j (i≠j). Region [max(L_i,L_j), min(R_i,R_j)] = [a', b'] ⊇ [a, b] where a = L_ℓ ≤ a'... wait ℓ = argmax L over all ops, so L_ℓ ≥ max(L_i,L_j) = a', so a ≤ a'. And R_r ≤ min(R_i,R_j) = b', so b ≥ b'. So region [a,b] ⊇ [a',b']. So the region for the optimal pair is a superset. So cover(a',b') ≤ cover(a,b) if the same op set... but exclusions differ ({i,j} vs {ℓ,r}).

Hmm. If the optimal cover of [a',b'] (excluding i,j) also excludes ℓ and r, then cover_{-ℓ,-r}(a,b) ≤ cover_{-i,-j}(a',b')... but wait, [a,b] ⊇ [a',b'], and we need to cover [a,b] not just [a',b']. So cover_{-ℓ,-r}(a,b) ≥ cover_{-ℓ,-r}(a',b'). Hmm, so it's not directly comparable. The region [a,b] is bigger so might need more ops, but exclusions are the same or fewer.

So the case-3 candidate might not capture the true optimum. Hmm. But maybe we can extend: consider case B with pairs (ℓ, j) for all j, and (i, r) for all i? Since region = [max(L_ℓ, L_j), min(R_ℓ, R_j)] = [L_ℓ, min(R_ℓ, R_j)] if L_j ≤ L_ℓ (true since ℓ is max L). So region = [a, min(R_ℓ, R_j)]. If R_j ≥ R_ℓ, region = [a, R_ℓ] = interval ℓ. If R_j < R_ℓ, region = [a, R_j].

Hmm, still O(M) queries for case B, each with exclusions. Ugh.

Let me think about the problem completely differently. Let me think about what the minimal solution looks like and try to find a clever characterization.

Let's think about the coverage requirements as constraints on the "type assignment". For each position p, we need at least one op covering p (with its chosen type).

Let's define for each op i: type 1 covers [L_i,R_i], type 2 covers the rest.

Hmm, think about it as: Let's define the "used" ops. Suppose we use k ops. 

Alternative: think about the complement: the uncovered set must be empty. Each unused op (type 0) covers nothing.

Let's think about the problem as a hitting/set cover with intervals. Hmm.

Let me try yet another angle: think about small answers and see if there's a pattern that suggests a simple algorithm.

Given the complexity, maybe I should look at this from the "known problem" angle. Let me think: The problem says "Determine whether this goal can be achieved. If it can, present one way to achieve it where the total cost is minimized." with N up to 1e6 and M up to 2e5. The sample answers are tiny (1 or 2). 

Hmm, maybe the key insight is that the answer is at most 2 if achievable? Let's check: is it true? Consider N=5, ops: [1,1],[2,2],[3,3],[4,4],[5,5] (M=5=N). Then answer = 5 (all op1). Any op2? op2 [1,1] covers [2,5]. So use op2 for [1,1] → covers 2,3,4,5; then we need position 1: op [1,1] as op1 covers 1 but it's used. Use op [2,2] as op1? covers 2. Hmm, position 1 needs op1 with L=1 (only op [1,1]) or op2 with L≥2 (ops [2,2]..[5,5]). So: op [2,2] as op2 covers [1,1]∪[3,5]. Then position 2 needs op1 with L≤2≤R: op [2,2] as op1 (used) — no. So infeasible? Let's enumerate more carefully. We need to cover position 1: either op1[1,1] (op1) or op2 with L ≥ 2. Position 5: op1[5,5] or op2 with R ≤ 4. Position 2: op1 [1,1]? no ([1,1] doesn't contain 2). op1[2,2] or op1[1,1]? no. So position 2 needs op1 [2,2] or op2 with (2 < L) or (2 > R): op2 of [3,3],[4,4],[5,5] cover 2; op2 of [1,1] covers [2,5] yes; op2 of [2,2] covers [1,1]∪[3,5], not 2.

Let's find min cover: Let's try 2 ops: op A and op B. Their union must be [1,5]. Each covers either a single point (as op1) or 4 points (as op2, complement of a point). Two ops: possibilities: {op1 op1} = 2 points. {op1, op2}: op2 gives 4 points (all but one), op1 gives 1 point: to cover 5 points we need op1's point ≠ the excluded point of op2. E.g., op [1,1] as op2 covers 2-5, and op [5,5] as op1 covers 5 — union = 2,3,4,5,5 → missing 1. op [2,2] as op2 covers {1,3,4,5}, op [1,1] as op1 covers {1} → missing 2. Hmm, op [1,1] as op2 covers {2,3,4,5}; need 1: op1 with L=1 → op [1,1] itself (used). So no. {op2, op2}: two 4-point sets, each missing one point; union = all 5 iff the two missing points differ: e.g., op [1,1] as op2 covers {2,3,4,5} (missing 1), op [5,5] as op2 covers {1,2,3,4} (missing 5) → union = {1,...,5}? {2,3,4,5} ∪ {1,2,3,4} = {1,2,3,4,5} ✓. So cost 2! Let me double check: op1 in input is (1,1); as op2 it sets x_j = 1 for j not in [1,1], i.e., j=2..5. op2 in input is (5,5); as op2 sets x_j=1 for j not in [5,5], i.e., j=1..4. Union: all. Yes! Cost 2. 

So my earlier claim that answer can be large is wrong in this example. Let's find an example with large answer. We need many ops and the min cover large. E.g., N = 100, ops: [1,1],[2,2],...,[100,100]? We showed 2 ops suffice. Let's think: with op2's, each op2 covers N-1 positions. Two op2's covering complements of disjoint... we need the two missing points to be different: any two ops with different (L,R) give union = everything? op2 of [L1,R1] misses [L1,R1], op2 of [L2,R2] misses [L2,R2]. Union misses [L1,R1] ∩ [L2,R2]. So if the two intervals are disjoint, union = everything → cost 2. So if there exist two ops with disjoint intervals [L_i,R_i], [L_j,R_j] (R_i < L_j or vice versa), then cost 2 (as op2's). Also cost 2 if there are two op1 intervals covering [1,N] (i.e., L_i=1, R_j=N with... union = [1,R_i] ∪ [L_j,N] = [1,N] iff R_i ≥ L_j - 1; if R_i = N then cost 1). Hmm.

So when is the answer > 2? We need: no single op with [1,N] as op1; no two ops covering everything. Hmm. Let's think of an example where the answer is large. 

Consider N = 4, ops: [1,4]? that's cost 1. Consider N=5, ops: [1,2],[2,3],[3,4],[4,5]. Two disjoint? [1,2] and [4,5]: disjoint → cost 2 with op2's: op2[1,2] covers {3,4,5}, op2[4,5] covers {1,2,3} → union {1,2,3,4,5} ✓ cost 2.

Hmm, so op2's are powerful. When is the answer large? We need all pairs of ops to overlap in a way that prevents cost-2 solutions. Let's think: cost 2 solutions:
- op2+op2: need two ops with disjoint intervals.
- op1+op2: op1 covers [L_i,R_i], op2 covers complement of [L_j,R_j]. Union = everything iff [L_j,R_j] ⊆ [L_i,R_i]. So need an op whose interval is contained in another op's interval (strictly? or equal? if equal, then op1 [L,R] and op2 with the same [L,R] → union = [L,R] ∪ complement = everything ✓). So if two ops i,j with [L_i,R_i] ⊆ [L_j,R_j], cost 2 (or if such an op has [L,R]=[1,N], cost 1).
- op1+op1: need [L_i,R_i] ∪ [L_j,R_j] = [1,N]: either one is [1,N] (cost 1), or (L_i=1 and R_j=N and R_i ≥ L_j - 1) or (L_j=1 and R_i=N and R_j ≥ L_i -1).

So cost 2 iff (exists two ops with disjoint intervals) or (exists a containment pair, including equal intervals) or (exists op with L=1 and op with R=N with the overlap condition).

Hmm interesting. So the answer is large only in special configurations. Let's think: when can the answer be ≥ 3?

For cost ≥3: all ops' intervals pairwise intersect (no disjoint pair), and no containment pairs (so all intervals are pairwise "crossing": L_i < L_j < R_i < R_j or L_j < L_i < L_j...), and not (exists L=1 op and R=N op with overlap).

Hmm, wait: if no containment and no disjoint pair, then intervals form a "crossing family". In such a family, sorted by L, the R's are also increasing (since if L_i < L_j and R_i > R_j then [L_j,R_j] ⊆ [L_i,R_i] — containment). So sorted by L increasing, R increasing, and L_j < R_i for i<j (crossing, no containment... wait containment is L_i ≤ L_j and R_j ≤ R_i. No containment means: for L_i < L_j, we need R_j > R_i). So sorted by L: L_1 < L_2 < ... hmm, or L_i = L_j possible? If L_i = L_j and R_i < R_j then containment. So no containment → all L distinct and all R distinct and sorted order matches.

Also: to cover position 1, we need op1 with L=1 or op2 with L ≥ 2. And position N: op1 with R=N or op2 with R ≤ N-1.

Hmm, so in this "crossing family" scenario, what's the answer? Let's think: with op2's: any two op2's have intersecting intervals so union misses the intersection → not everything. So op2's alone can't cover. One op1 + one op2: need containment → none. Two op1's: need L=1 and R=N. So if the family has an op with L=1 and an op with R=N, then: cost 2 (op1 with L=1 covers [1,R_i], op1 with R=N covers [L_j,N]; union = [1,N] iff R_i ≥ L_j - 1; since intervals cross... L_1 = 1, L_k = ? and R_k = N. Hmm let me index: sorted by L: interval 1 has L=1; interval M has R=N (largest L also largest R). Union [1,R_1] ∪ [L_M, N] = [1,N] iff R_1 ≥ L_M - 1. Since they all cross... if M ≥ 2, then L_1 < L_M and R_1 < R_M = N. Is R_1 ≥ L_M - 1? Not necessarily.

Hmm, let's construct a large-answer example: N = 1000, ops: intervals [1, 2], [3,4], [5,6], ...? No — those are disjoint → cost 2. We need crossing intervals: L_i < L_j < R_i < R_j. E.g., intervals [1,10], [2,20], [3,30], ..., but then union covers [1, ...]. Let's think: intervals [i, 2i] for i=1..k. These are crossing? [1,2] and [2,4]: share point 2, and [1,2] ⊆ [2,4]? No ([1,2] not ⊆ [2,4] since 1 ∉). Disjoint? No, they share 2. Containment? [1,2] ⊆ [2,4]? no. [2,4] ⊆ [1,2]? no. OK crossing (touching). Hmm.

Let's just think about when the answer can be large. To cover [1,N] we need lots of ops. With op2's covering almost everything, the only way to have a large answer is if op2's are not usable... but op2's are always usable (any op can be op2). Using two op2's, the union misses [L_i,R_i] ∩ [L_j,R_j]. To cover everything with k op2's, we need the intersection of all chosen intervals to be empty. Since intervals are on a line, the intersection of a family of intervals is empty iff... Helly: in 1D, if every two intersect then all intersect. So if all intervals pairwise intersect, then any family has a common point → uncovered. So with all pairwise intersecting intervals, we can use at most 1 op2 usefully... Actually we can use op2's but their common intersection remains uncovered.

So: if all intervals pairwise intersect (no disjoint pairs), then any solution uses ≤ 1 op2 op usefully? Hmm, more precisely: the uncovered set includes the common intersection point of all op2-chosen ops. So we can use at most... hmm, we can use multiple op2 ops but only one matters (the one whose interval... hmm). Actually: if all pairs intersect, then for any set S2 of op2 ops, ∩_{i∈S2}[L_i,R_i] ≠ ∅, and those positions are uncovered by op2's. So they must be covered by op1's. So the answer ≥ (min cover of that intersection by op1's) + 1 (if S2 nonempty) or min cover of [1,N] by op1's.

Hmm, so: in the "all pairwise intersect" case, the answer = min(cover [1,N] with op1's, 1 + min over i of cover([L_i,R_i] with op1's excluding i), ...). And since all intervals pairwise intersect, cover with op1's: the union of all intervals is a single interval [minL, maxR]; to cover [1,N] with op1's we need minL = 1 and maxR = N and then... the greedy might need many ops if there are gaps. Example: intervals all containing a common point, e.g., all contain point 5, N=10, and they cover [1,10]? If they cover [1,N] then greedy uses few... hmm, no: they could cover [1,N] with many ops: e.g., intervals [1,5]... no wait they must all contain point 5. [1,5], [2,5], [3,5]... those are contained in [1,5]. Hmm, to cover [1,10] with intervals all containing 5: [1,5],[4,10] suffices → cost 2. To force a large cost, we need many ops but each op2-useless. But if the intervals all contain a common point c, and we need to cover [1,N]: we need op1's covering [1,c-1] and [c+1,N] etc. Covering [1,c-1] with intervals all containing c: the leftmost parts... e.g., [1,c], [2,c], [3,c], ..., [c,c] — to cover [1,c-1] we need all of them! So N = c, intervals [i,c] for i=1..c: all contain c. But wait, [1,c] and [2,c]: containment! [2,c] ⊆ [1,c]. So containment exists → cost 2 (op1 [1,c] + op2 [2,c] covers [2,c]∪complement of [2,c] = everything? op1 [1,c]=[1,N] covers everything → cost 1). Hmm right, since c=N, [1,c] = [1,N].

Let me construct: common point c, N > c. Intervals must all contain c and cover... to have a large answer we need the union to require many ops. E.g., intervals: [1, c], [c, N] — that's 2. Hmm. To need many: we need gaps? But all intervals contain c.

Hmm, so if all intervals pairwise intersect, then the answer... Let's think: the union of all intervals is [minL, maxR]. If minL = 1 and maxR = N, then we need to cover [1,N] with op1's. The greedy: from 1, jump to R of the op with L=1 (or the best). Hmm, but with all intervals containing a common point c, the interval containing c... Let's think: to cover [1,N] with op1's where all intervals contain c: the ops covering positions [1, c-1]: those with R ≥ ... they all contain c so they cover c. So position c is covered by all. To cover [1,c-1], we need intervals that extend to the left; the leftmost coverage: we need an interval with L=1. Then next uncovered point... Let's construct: c = 5, N = 10. Intervals: [1,5], [2,5]? contained. Hmm, to avoid containment, sorted by L increasing, R increasing: L_1 < L_2 < ... and R_1 < R_2 < ..., and pairwise intersecting: R_1 ≥ L_k (the smallest R must be ≥ the largest L). So maxL ≤ minR. And all intervals contain [maxL, minR]. To cover [1,N] with op1's: need minL=1, maxR=N. Intervals: [1, x_1], [2, x_2], ..., [k, x_k] with x_1 < x_2 < ... < x_k = N and k ≤ x_1 (since maxL = k ≤ minR = x_1). And to cover [1,N]: the union is [1,N] iff consecutive... since they all contain point x_1... hmm, [1,x_1] ∪ [2,x_2] ∪ ... The union is [1,N] as long as each interval overlaps the previous: since [i, x_i] and [i+1, x_{i+1}] with i+1 ≤ x_i (because k ≤ x_1 ≤ x_i), they overlap. So the union is [1, N] and greedy: from 1: best R among L ≤ 1 = x_1. Jump to x_1 + 1. Then best among L ≤ x_1+1: if x_1 + 1 ≤ k then it's x_k = N... Hmm. Let's take k = x_1: intervals [1,x_1],[2,x_2],...,[x_1, x_k]. Hmm, e.g., x_1 = 3: intervals [1,3],[2,4],[3,5]: maxL = 3 ≤ minR = 3 ✓. N = 5: cover [1,5]: from 1: best = 3 → p=4; from 4: best R with L ≤ 4 = 5 → p=6 > 5. So 2 ops. Hmm, greedy is efficient.

To make the answer large, we need the intervals to be spread out such that covering requires many steps: the classic "many disjoint-ish intervals" case, but that requires no common point... 

Let's think about it: for the answer to be large with op1-only, we need many ops in the greedy chain. E.g., intervals [1,10],[5,20],[15,30],[25,40],...: these all pairwise intersect? [1,10] and [15,30] are disjoint! So cost 2 via op2's. Hmm. So for a large answer, we need all intervals pairwise intersecting, which means all contain a common interval [maxL, minR], and then the greedy chain... Let's think: the greedy from 1: best[1] = R of op with L=1 (if exists). Then p = R+1. Then best[p]: since all intervals contain [maxL,minR] and p ≤ ... hmm.

Let's try to construct a large answer with all pairwise intersecting: N = 10. Intervals: [1,10]? cost 1. Let's avoid: we need maxR < N or minL > 1 for infeasibility... but then it's -1 probably. Hmm: for feasibility we need to cover position 1 and N.

Let's think about the answer being large: answer = min over cases. In case 0 (op1 only), the greedy chain length. All intervals pairwise intersect. Then the union is [minL, maxR] and if minL=1, maxR=N the union is [1,N]. The greedy chain: from 1 → best[1]+1 = R_{L=1}+1. Hmm, since all intervals pairwise intersect and we start at 1... The greedy could take many steps: e.g., intervals [1,2],[2,3],[3,4],...? Those are pairwise intersecting? [1,2] and [3,4] are disjoint. No good.

Since all pairwise intersect: maxL ≤ minR. So all intervals contain the point maxL. Greedy from 1: best[1] = R of the op with L=1 = maxR? No: R of the op with L = 1; but since sorted by L ascending and R ascending (as shown, no containment + no disjoint), the op with L=1 has the smallest R. Hmm, but not all intervals need have distinct L. Let's just say intervals sorted by L: L_1 ≤ ... ≤ L_k, R_1 ≤ ... ≤ R_k, and pairwise intersecting means R_1 ≥ L_k. Greedy from 1 (assume L_1 = 1): best[1] = max{R_j : L_j ≤ 1} = R_1 (if L_1 = 1 and any others with L=1 have larger R... but if two ops have L=1 then one contains the other → containment. So assume distinct L: L_1 = 1 < L_2 < ... < L_k). p = R_1 + 1. Since R_1 ≥ L_k, we have p ≥ L_k + 1 > L_k. So best[p] = maxR = R_k. So p = R_k + 1. So the greedy takes 2 steps (if R_1 ≥ L_k). So cost 2!

Interesting. So if all intervals pairwise intersect and cover [1,N] (minL=1, maxR=N), then cost 2 with op1's. And if there's a containment pair, cost 2. If there's a disjoint pair, cost 2. Hmm! So the answer is ≤ 2 whenever... hmm, let's see. Let's reconsider.

Claim: The answer is 1 if some op has [1,N] as op1... Hmm, but also: is the answer always ≤ 2 when feasible? Let's check sample 3: N=5, ops [1,3],[2,5]. Disjoint? No. Containment? [1,3] ⊆ [2,5]? no. [2,5] ⊆ [1,3]? no. So no disjoint pair, no containment pair. Answer = 2 (as given). OK consistent with ≤2.

Sample 4: -1.

Is there a feasible instance with answer 3 or more? Let's think. We need: no op with [1,N]; no disjoint pair; no containment pair; not (L=1 op and R=N op with R_1 ≥ L_k - 1)... Let's think about feasibility in general: we need to cover position 1: op1 with L=1 or op2 with L≥2 (any op except those with L=1). Position N: op1 with R=N or op2 with R ≤ N-1 (any op except those with R=N).

Hmm, let's think about when the answer could be ≥ 3. Suppose all intervals pairwise intersect (so all contain common interval [maxL, minR] = [a,b] with a ≤ b). Then op2's can't cover everything. And we showed: if a=1 and b=N, then op1's cover everything in 2 steps... wait, we showed the greedy takes 2 steps when L_1 = 1 and R_k = N and R_1 ≥ L_k. Right. So if the common interval [a,b] with a = 1, b = N: all intervals = [1,N] → cost 1.

If a > 1: position 1 must be covered by op1 with L=1 or op2 with L ≥ 2. Since a = maxL > 1, there are ops with L ≥ 2, so op2 with L≥2 exists. So we can cover [1, a-1]... wait, op2 with L = a covers [1, a-1] ✓ (that's the prefix). Similarly for the right: if b < N, op2 with R = b covers [b+1, N]. So using op ℓ (max L, covering [1,a-1]) and op r (min R, covering [b+1,N]), we cover [1,a-1] ∪ [b+1,N]. Remaining: [a,b] must be covered by op1's. Since all intervals contain [a,b], each op1 covers... but we need to cover [a,b] fully. Hmm: the union of op1 intervals: [minL, maxR] ⊇ [a,b] ✓. So the union covers [a,b] but we might need many ops to cover [a,b] specifically! E.g., intervals within [1,N]: hmm, but each interval contains [a,b]. So each interval ⊇ [a,b]. To cover [a,b] with such intervals: the op with... hmm, all ops contain [a,b], so any single op covers [a,b] → cost 1 + 1 = 2 (if we have ops with L ≥ 2 and R ≤ N-1... careful about exclusions).

Hmm OK, so in the "all pairwise intersect" case: if a > 1 and b < N: use op ℓ as op2 (covers [1,a-1]) — wait but then [a,b] must be covered by op1's, and any op covers [a,b]. But we need op ℓ not used as op1 (it's used as op2). So use another op as op1: any op j ≠ ℓ covers [a,b] ⊇ middle. So cost 2: op ℓ as op2 + op j as op1 (covering [a,b], hence everything: [1,a-1] ∪ [a,b] ∪ ... wait we also need [b+1,N]. Hmm, op j as op1 covers [L_j,R_j] ⊇ [a,b] but maybe not [b+1,N]. Let's redo: we need [1,N] covered: [1,a-1] by op2 ℓ, [b+1,N] by op2 r, and [a,b] by op1. If ℓ ≠ r, we need 2 op2's plus op1's covering [a,b]: any single op j (≠ ℓ, r) covers [a,b] since all intervals contain [a,b]. So cost 3? But wait, maybe we can be smarter: if b < N, use op r as op2 (covers [b+1,N]); then need [1,b] covered by op1's: any op covers... hmm, op ℓ covers [a, R_ℓ] and all ops contain [a,b]. Hmm, [1,b] needs covering by op1's: the op with L=1? If minL = 1 then the op with L=1 has R = R_1 ≥ L_k ≥ a. Hmm, [1,b] covered by op1's: need union ⊇ [1,b]. Since all intervals contain [a,b] and minL = 1... the op with L=1 covers [1,R_1] ⊇ [1,a]... and we need up to b. Hmm, R_1 might be < b. Then we need more ops. Hmm, but wait: all intervals contain b, so the op with L=1 has R_1 ≥ b! (since it contains [a,b] means R_1 ≥ b). Yes! All intervals contain [a,b] so each has L ≤ a and R ≥ b. So the op with L = minL = 1 covers [1, R] ⊇ [1,b] since R ≥ b. 

So: if minL = 1: op with L=1 as op1 covers [1,b]; then need [b+1,N] covered: if b = N, done (cost 1); else op r (min R) as op2 covers [b+1,N] if R_r = b ≤ N-1 ✓ and r ≠ the L=1 op. Hmm, if the only op with minL=1 is also the min R op... Let's not worry; the point is the answer seems small (≤3) in these cases.

Let's try to construct an example with answer ≥ 3. Hmm, from the above analysis: 
- If there are two ops with disjoint intervals → cost 2.
- If there are two ops with containment ([L_i,R_i] ⊆ [L_j,R_j], including equality) → cost 2 (op1 j + op2 i? let's verify: op2 i covers complement of [L_i,R_i], op1 j covers [L_j,R_j] ⊇ [L_i,R_i]. Union = complement ∪ [L_j,R_j] = everything ✓. If [L_i,R_i] = [L_j,R_j] but i ≠ j, still fine: op1 j covers [L,R], op2 i covers complement ✓. If i = j (same op) then we can't use both types → need different handling.)
- If there's an op with L=1 and an op with R=N: op1 on the L=1 op covers [1,R_i], op1 on the R=N op covers [L_j,N]. Union = [1,N] iff R_i ≥ L_j - 1. If R_i < L_j - 1, then the intervals are disjoint → cost 2 via op2's. So either way cost ≤ 2! 

Wow, so: if there's an op with L=1 and an op with R=N → cost ≤ 2. If there's a containment pair (distinct ops) → cost ≤ 2. If there's a disjoint pair → cost ≤ 2.

Otherwise: all pairs are "crossing" (L_i < L_j < R_i < R_j or symmetric), meaning no L=1 op or no R=N op... Let's think: if no disjoint pair and no containment pair and no (L=1 & R=N) pair. 

Hmm, so what's left? Let's consider: no op with L=1 and no op with R=N (or both conditions... let's enumerate).

Case: There's an op with L=1 but no op with R=N. Then maxR < N. Position N must be covered by op2 with R ≤ N-1: since all ops have R ≤ maxR < N, any op works as op2 for position N. Hmm, so we can cover position N with op2. But then the rest must be covered.

Hmm, let's think about whether the answer can be ≥ 3 in such cases. Let's take N=10, ops: [1,5], [2,6], [3,7], [4,8], [5,9]? Let's check: maxR = 9 < 10. Pairwise intersect? [1,5] and [4,8] intersect at 4,5. [1,5],[5,9] share 5. All pairwise intersect ✓ (since maxL = 5 ≤ minR = 5). No containment? [1,5] ⊆ [2,6]? no. ✓. L=1 exists, R=N=10 doesn't exist. So position 10 must be covered by op2: any op as op2 covers [R+1,10] ∋ 10 ✓ but misses its interval. So we need: some op as op2 (say op j) covering [R_j+1, N] and covering 1... and the rest covered by op1's.

Let's compute the true optimum: ops: A=[1,5], B=[2,6], C=[3,7], D=[4,8], E=[5,9]. Union of all = [1,9]; position 10 uncovered. So we must use at least one op2. Say op E as op2: covers [1,4] ∪ [10,10]. Then need [5,9] covered by op1's: A covers [1,5], so [5,5]; D=[4,8] covers [5,8]; C=[3,7]; so [5,9] needs: D covers [4,8], then 9 uncovered; E is used. So need another op covering 9: only E covers 9 (R=9 max). E is used as op2. So infeasible with E as op2? Let's try op D as op2: covers [1,3] ∪ [9,10]. Need [4,8] covered by op1's: A=[1,5] covers 4,5; B=[2,6]; C=[3,7] covers 7; 8 needs an op with R ≥ 8: D only (R=8). D used. Infeasible. Op C as op2: covers [1,2] ∪ [8,10]. Need [3,7] covered by op1's from {A,B,D,E}: A=[1,5] covers 3,4,5; D=[4,8] covers 5-7 ✓. So A + D covers [3,7]? A covers [1,5], D covers [4,8] → union [1,8] ⊇ [3,7] ✓. So ops: C as op2, A as op1, D as op1 → cost 3. Coverage: C op2 covers [1,2],[8,10]; A op1 covers [1,5]; D op1 covers [4,8]. Union: [1,2]∪[1,5]∪[4,8]∪[8,10] = [1,10] ✓. Cost 3.

Can we do cost 2? Options: two op1's: union would be two intervals; need to cover [1,10] but maxR = 9 → 10 uncovered. ✗. One op1 + one op2: op2 i covers complement of [L_i,R_i], op1 j covers [L_j,R_j]; union = everything iff [L_i,R_i] ⊆ [L_j,R_j] — no containment pairs ✗. Two op2's: union misses [L_i,R_i]∩[L_j,R_j] ≠ ∅ ✗. So cost 3 is the answer here. 

So the answer can be 3. Can it be larger? Let's think... Let's try to construct a larger answer. Hmm, in the above, the answer 3 came from: op2 covering the "tail" and 2 op1's covering the middle. Let's try to make the middle need many op1's.

The middle to cover with op1's: after choosing op2 for the tail. Hmm, let's think: ops with all containing a common point (maxL ≤ minR) and maxR < N (so tail needs op2). Also minL... to cover position 1: op1 with L=1 or op2 with L ≥ 2.

Let's design: N = 100. Ops: [i, 100]? no that's R=N. Let's design: we want, after using one op2 to cover the tail [b+1,N], the region [a', b] to be covered by many op1's. Hmm, but all ops contain the common interval [maxL, minR] = [a,b]. So each op covers [a,b]. So the region [a,b] is covered by any single op. And the region [1,a-1]: needs covering too (if the op2 used for the tail doesn't cover the head). Hmm: op2 r covers [1, L_r - 1] ∪ [b+1, N]. If L_r ≤ 1... L_r ≥ 1; L_r = 1 means op r has L=1. Hmm.

So the regions to cover: [1, a-1] (head), [a,b] (middle, free), [b+1,N] (tail). If op r (min R = b) has L_r > 1, then it covers [1, L_r - 1] which covers part of the head. Hmm.

Let's think: we want a large answer. Let's consider: all ops contain common interval [a,b]. The head [1,a-1] must be covered by op1's or by op2's wings. Since ops have L ≥ 1 and all contain [a,b]... an op1 covering position 1 must have L=1. If no op has L=1, then position 1 must be covered by op2's wing: any op with L ≥ 2 works (all ops with L ≥ 2 cover [1,L-1] ∋ 1). Hmm, so if all ops have L ≥ 2, then any op as op2 covers position 1 (and its own interval is uncovered). 

So the structure: to cover everything, we need: for each position p, at least one used op covering p. Let's think about the general lower bound. Hmm.

Let's think about how large the answer can be. Let's think about the case where the answer is large. We showed: answer ≤ 2 if (disjoint pair) or (containment pair with distinct ops) or (L=1 op and R=N op exist). So for answer ≥ 3: 
- No two ops with disjoint intervals → all pairwise intersect → all contain common [a,b], a = maxL, b = minR.
- No containment pair among distinct ops → for L_i < L_j: R_j > R_i; and if L_i = L_j then R_i = R_j (same interval, duplicated ops allowed? The problem doesn't say intervals are distinct. Hmm, if two ops have identical intervals, then containment with distinct ops → cost 2. So for answer ≥3, all intervals distinct and pairwise crossing.)
- Not (L=1 and R=N both exist).

With all pairwise intersect and pairwise crossing (strictly): sorted by L: L_1 < L_2 < ... < L_k, R_1 < R_2 < ... < R_k, and R_1 > L_k (strict crossing: for i<j, L_i < L_j < R_i < R_j? We need no containment: not (L_j ≥ L_i and R_j ≤ R_i) ✓ since R_j > R_i. And not disjoint: R_i > L_j ✓.)

So a = maxL = L_k, b = minR = R_1, and a ≤ b (since R_1 > L_k). So [a,b] = [L_k, R_1] is contained in all intervals.

Now, no op with L=1 or no op with R=N. Sub-case: 
(i) L_1 > 1 (no op with L=1) and R_k = N. Then position 1 needs op2 (any op, since all have L ≥ L_1 > 1) ✓. Position N needs op1 with R=N (op k) or op2 with R ≤ N-1 (any op except those with R=N).
(ii) L_1 = 1 and R_k < N: position N needs op2 (any op has R ≤ R_k < N) ✓.
(iii) neither.

Let's explore case (ii): L_1 = 1, R_k < N. Then to cover position N we need an op2. Let's say op j is op2: covers [1, L_j - 1] ∪ [R_j+1, N]. The remaining region to cover with op1's: [L_j, R_j] (excluding op j). Since all intervals pairwise cross... Hmm, and position 1: covered by op1 op 1 (L=1) ✓ or by op j's wing if L_j ≥ 2.

So we need to cover [L_j, R_j] with op1's from the other ops. Since all other ops contain [a,b] = [L_k, R_1]... The region [L_j, R_j]: hmm.

Let's try to construct a large answer in case (ii). Let's say N = 1000. Ops: intervals [i, x_i] with increasing... we need each op's interval to cross others, and after picking one op as op2 to cover the tail, the region [L_j, R_j] needs many op1's.

Let's think: take ops [1,10],[2,11],[3,12],...,[m, 9+m]. All cross each other pairwise (L_i < L_j < R_i? for i<j: L_i = i < j = L_j; R_i = 10+i < 11+j = R_j ✓; need no disjoint: R_i = 10+i > L_j = j iff 10 > j - i, i.e., j - i < 10. So we need m ≤ 10 for all pairs to intersect. Hmm, right: pairwise intersecting requires maxL ≤ minR: L_m = m ≤ R_1 = 10 → m ≤ 10.

So with k ops pairwise intersecting, we have L_k ≤ R_1. Sorted: L_1 < ... < L_k ≤ R_1 < ... < R_k. Now, for case (ii): R_k < N. Use op j as op2: covers [1,L_j-1] and [R_j+1,N]. Remaining region [L_j, R_j] must be covered by op1's excluding j. All ops contain [L_k, R_1]. The region [L_j, R_j]: its left part [L_j, L_k - 1] (if L_j < L_k) hmm, since all ops contain [L_k,R_1], an op1 covers positions ≥ L_i and ≤ R_i. To cover [L_j, R_j]: the ops available include those with L ≤ L_j and R ≥ ... 

Since L_1 < L_2 < ... and R_1 < R_2 < ...: to cover [L_j, R_j] greedily: start at L_j: best R among L_i ≤ L_j = R_j (op j excluded) → R_{j-1}. Then p = R_{j-1}+1; best R among L_i ≤ R_{j-1}+1: L_i ≤ R_{j-1}+1 means i ≤ ... Since L_i increases and R_i = L_i + 9 (in my construction) → R_{j-1} + 1 = L_j + 9... So the ops with L_i ≤ L_j + 9 are i ≤ j+9 but j+9 ≤ k... So best = R_{k} (if k ≤ j+9). Hmm, so the chain jumps far. The greedy is efficient because of the "crossing" structure.

To make the greedy chain long, we want the intervals to be "staircase" with small increments... but then they'd have disjoint pairs unless they all share a common point.

Hmm! Let's think: pairwise intersecting family: all contain [L_k, R_1] with L_k ≤ R_1. The intervals: [L_1,R_1], [L_2,R_2], ..., [L_k,R_k] with L increasing and R increasing. Since all contain [L_k, R_1]: L_i ≤ L_k and R_i ≥ R_1 for all i. Wait, that's wrong: L_i ≤ L_k is true (L_k is max L) ✓, and R_i ≥ R_1 (R_1 is min R) ✓. So every interval contains [L_k, R_1]! Yes.

So the common interval is [a,b] = [L_k, R_1] ⊆ every interval. Now, the ops sorted by L increasing = sorted by R increasing.

Now consider covering with op1's: we need [1,N] covered. Let's think about the worst case: we need an op2 to cover either the head [1, a-1]... hmm, no. Let's think about which positions are "hard": 

Every op covers [a,b]. So position range [a,b] is covered by any single op.

Region [1, a-1]: covered by op1's with L ≤ ... an op1 covers [L_i, R_i]; to cover position p < a, need L_i ≤ p. To cover the whole [1,a-1], the greedy: from 1: best[1] = R_i for the ops with L_i = 1... Since L_1 < L_2 < ... < L_k = a, and if L_1 = 1, then best[1] = R_1 = b. So p = b+1 → covered in 1 op (op 1 covers [1,b] ⊇ [1,a-1] since b ≥ a-1? b = R_1 ≥ a > a-1 ✓). Then p = b+1; best[b+1] = max R_i with L_i ≤ b+1: since L_k = a ≤ b+1, so all ops qualify → R_k. p = R_k+1. So if R_k = N, done: 2 ops (op 1 and op k). If R_k < N, then positions R_k+1..N uncovered → need op2 with R ≤ N-1: any op j as op2 covers [R_j+1, N] ∋ N ✓, but then op j's own interval is not covered.

So in case (ii) with L_1 = 1: solution: op1 as op1 (covers [1,b]), then [b+1, N] needs coverage: use op k as op2 (covers [1, L_k -1] ∪ [R_k+1, N] = [1,a-1] ∪ [b+1,N]); then [a, b]... wait we need [a,b] covered too (or is [a-1+1...]). Let's see: op 1 as op1 covers [1, b] (R_1 = b). op k as op2 covers [1,a-1] and [b+1,N]. Union: [1,b] ∪ [b+1,N] = [1,N] ✓ (as long as R_1 = b ≥ a - 1, which holds since b ≥ a). So cost 2! Provided op 1 ≠ op k, i.e., k ≥ 2.

Hmm! So in case (ii) with L_1 = 1 and k ≥ 2, cost ≤ 2. What if k = 1 (single op)? Then cost: op1 as op1 covers [1,N]? Only if R_1 = N. Hmm, if k=1 and R_1 < N: single op [L_1, R_1]; op2 covers complement. Neither covers everything → -1.

OK so let's carefully redo the analysis. It seems like the answer is small: at most ~3? Let's check the example I constructed: ops [1,5],[2,6],[3,7],[4,8],[5,9], N=10. Sorted by L: L_1=1, R_1=5; L_2=2,R_2=6; L_3=3,R_3=7; L_4=4,R_4=8; L_5=5,R_5=9. Check: L_5 = 5 ≤ R_1 = 5 ✓ pairwise intersect (touching at 5). No containment ✓ (R increasing with L). L_1 = 1 ✓, R_k = 9 < N = 10.

Per my analysis above: op 1 as op1 covers [1,5]. op k = op 5 as op2 covers [1,4] ∪ [10,10]. Union = [1,5] ∪ [1,4] ∪ [10,10] = [1,5] ∪ {10}. Missing 6,7,8,9! 

Ah, I made an error: op 1 as op1 covers [1, R_1] = [1,5], and b = R_1 = 5. But then [b+1, N] = [6,10]. op k as op2 covers [R_k+1, N] = [10,10]. So we need [6,9] covered — by op 1? No. Hmm, so my claim "op 1 covers [1,b] and op k covers [b+1,N]" is wrong: op k as op2 covers [R_k+1,N] = [10,10], not [b+1,N]. I confused R_k with R_1. Let me redo.

OK so let's redo the analysis. In case (ii): L_1 = 1, R_k < N, all intervals contain [a,b] = [L_k, R_1], R_k = maxR < N.

To cover [R_k+1, N] (the tail beyond all intervals), we need an op2 with R ≤ N-1 (any op j) → covers [R_j+1, N] ⊇ [R_k+1, N] ✓. But op j's interval [L_j, R_j] is then uncovered by that op. So the rest must be covered by other op1's: we need to cover [1,N] \ [R_j+1,N] = [1, R_j] using op1's excluding j. Hmm. Also we could use two op2's.

Let's reconsider. In the example: N=10, ops A=[1,5],B=[2,6],C=[3,7],D=[4,8],E=[5,9]. Tail [10,10] needs op2. Options: op j as op2, then cover [1,R_j] with op1's excluding j.
- j = E ([5,9]): cover [1,9] with {A,B,C,D} as op1: union = [1,8] ∌ 9 ✗. Actually greedy: from 1: best among L≤1: A → 5. p=6: best among L ≤ 6: A,B,C,D (L=1..4 ≤6) → max R = 8 → p=9 > ... we need to cover up to 9: p=9 ≤ 9: best among L ≤ 9: still D (R=8) → 8 < 9 ✗ infeasible.
- j = D ([4,8]): cover [1,8] with {A,B,C,E}: from 1: A → 5; p=6: best among L≤6: A,B,C,E(L=5≤6) → R=9 (E) → p=10 > 8 ✓. So cost 3: D as op2, A and E as op1. Matches my earlier finding (cost 3).
- j = C ([3,7]): cover [1,7] with {A,B,D,E}: from 1: A→5; p=6: best L≤6: A,B,D,E → max R = 9 → p=10 > 7 ✓ → cost 3: C op2, A op1, E op1 ✓ (same as before).
- j = B: cover [1,6] with {A,C,D,E}: from 1: A→5; p=6: best: A,C(L=3),D,E → R=9 → p=10>6 ✓ cost 3.
- j = A ([1,5]): cover [1,5] with {B,C,D,E}: from 1: best L ≤ 1: none (B has L=2) ✗. So infeasible... unless we use 2 op2's. Two op2's: their intervals intersect (all pairwise intersect) → common point uncovered ✗. So j=A infeasible with 3 total; other j's give 3.

So answer 3 ✓ matches.

Now can we get 4? Let's think about the structure: for answer ≥ 3, we need all pairwise intersecting (so all contain [a,b]) and no containment pairs and no (L=1 & R=N) pair.

Sub-case analysis for the answer ≥ 3:
Let k = number of ops. Sorted: L_1<L_2<...<L_k, R_1<...<R_k (strict, since no containment and no duplicates... duplicates would be containment with distinct ops → cost 2; so all distinct and strictly increasing both).

Positions not covered by any op1: [1, L_1) and (R_k, N]. So if L_1 > 1 or R_k < N, we need op2's.

Let's think about the minimal solution structure. Let's think about the problem in this restricted setting (all intervals contain [a,b] = [L_k, R_1]).

We need to cover [1,N]. Note [a,b] ⊆ [L_k, R_1] hmm, [a,b] = [L_k, R_1] exactly. So [a,b] is covered by every op.

Positions to cover: [1, a-1], [a,b] (easy), [b+1, N].

Hmm, wait: [1,a-1] = [1, L_k - 1] and [b+1,N] = [R_1+1, N].

Now, op1 i covers [L_i, R_i]. Note L_i < L_k = a for i < k, and R_i > R_1 = b for i > 1.

Interesting: op1 op_i for i<k extends to the left of a; op1 op_i for i>1 extends right of b.

To cover [1, a-1]: need op1's with L_i covering these positions. Position a-1 = L_k - 1: need op with L_i ≤ L_k - 1 and R_i ≥ L_k - 1: ops i<k have R_i > R_1 ≥ a > L_k - 1 ✓ (since R_1 = b ≥ a). So any op i < k covers position a-1 as op1. Also op2 ops cover [1, L_j - 1] ∋ a-1 iff L_j ≥ a = L_k, i.e., j = k. So position a-1 is covered by op1 (i<k) or op2 (j=k).

Similarly position b+1 = R_1+1: covered by op1 with L_i ≤ R_1+1 ≤ R_i: ops i>1 have L_i > L_1... hmm, L_i ≤ R_i; R_i > R_1 = b so ops i ≥ 2 have R_i ≥ R_2 > b ✓, and L_i ≤ ? L_i < L_k ≤ R_1 + 1 ✓ (L_i < L_k ≤ b < R_1+1). So any op i ≥ 2 covers position b+1 as op1. And op2 op_j covers [R_j+1,N] ∋ b+1 iff R_j ≤ b, i.e., j=1.

So the structure: we need to cover the head [1, a-1] and tail [b+1, N].

Let's think about covering the head [1,L_k -1] with op1's: the ops with L_i < L_k. The greedy: from 1, need an op with L_i = 1... Positions 1..a-1: to cover position 1, need op1 with L_i = 1 (i.e., L_1 = 1) or op2 with L_j ≥ 2.

Hmm OK. Let's think about the general problem again but now in the restricted setting. The answer = min over structures. Let's think about which ops to use.

Let's define the problem: cover [1,N]. All intervals contain [a,b]. Let me think about it as: choose a set S of ops with types. Hmm.

Let me think about the answer's possible values: 1, 2, 3, 4, ...? Let's try to construct an answer-4 instance.

We need: all pairwise intersecting, no containment. So intervals: L_1<...<L_k, R_1<...<R_k, L_k ≤ R_1.

Let's think about what makes the answer large. We need to cover [1, a-1] = [1, L_k-1] and [b+1,N] = [R_1+1,N].

Suppose we use op2 for the tail: op j as op2 covers [1,L_j-1] ∪ [R_j+1,N]. Then [1,N] \ ([R_j+1,N]) = [1,R_j] must be covered by op1's excluding j. Since all intervals contain [a,b] and j's interval is [L_j, R_j]:

Cover [1,R_j] with op1's excluding j: greedy: from 1: need L_i = 1... Suppose L_1 = 1. Then best[1] = max R_i with L_i ≤ 1 = R_1 = b (if only op1 has L=1). p = b+1. Then best[b+1] = max R_i with L_i ≤ b+1: all ops have L_i < L_k ≤ b+1 → R_k. p = R_k+1 > R_j ✓ done. So cost 2 op1's + 1 op2 = 3, if op k ≠ j. So answer ≤ 3 when L_1 = 1, k ≥ 2, and the op2 choice j ≠ k. But we also need R_j + 1 ≤ N... and we need to cover the tail [R_k+1, N]: op j as op2 covers [R_j+1,N] ⊇ [R_k+1,N] iff R_j ≤ R_k ✓ always. So cost 3: op1 (L=1) + op1 (max R) + op2 (any j ≠ k). Hmm, but wait: we need to double check the greedy for covering [1, R_j] — we covered [1,b] and [a... ] hmm let me redo: op1 op with L=1 covers [1, R_1] = [1,b]. op1 op k covers [L_k, R_k] = [a, R_k]. Union: [1,b] ∪ [a,R_k] = [1,R_k] (since a ≤ b ✓). Then op j as op2 covers [R_j+1,N] ⊇ [R_k+1,N]. Total coverage: [1,R_k] ∪ [R_k+1,N] = [1,N] ✓ with 3 ops (need j ≠ the two op1's, i.e., j ∉ {1st op, op k}).

So if k ≥ 3, we can pick j ∉ {op with L=1, op k} → cost 3. If k = 2: ops [L_1,R_1],[L_2,R_2] with L_1 < L_2 ≤ R_1 < R_2. Then the ops are: op1 (L=1 assumed) and op2. We need 3 ops but only 2 exist → cost 2? Let's check: can we cover with 2? op1 as op1 covers [1,b]; op2 as op2 covers [1,L_2-1]∪[R_2+1,N] — union = [1,b] ∪ [R_2+1,N], missing (b, R_2] nonempty ✗. op1 as op1 [1,b], op2 as op1 [L_2, R_2]: union = [1, max(b,R_2)] = [1,R_2]; missing (R_2,N] if R_2<N ✗. So need... if L_2 ≤ 1? L_1 < L_2 so L_1 ≥ 1, L_2 ≥ 2. Hmm. So with k=2 and L_1 = 1, R_2 < N: we need 3 ops but only 2 → maybe -1? Let's check: positions R_2+1..N must be covered by op2's (since maxR = R_2 < N). Position 1: op1 with L=1 (op1) or op2 with L≥2 (op2, since L_2 ≥ 2 ✓). Options: 
- op1 as op1, op2 as op2: coverage [1,b] ∪ ([1,L_2-1] ∪ [R_2+1,N]) → missing (b, R_2] ✗ (nonempty since b=R_1 < R_2).
- op1 as op2, op2 as op1: [1,L_1-1]... wait op1 as op2 covers [1, L_1-1] ∪ [R_1+1,N] = ∅ ∪ [b+1,N] (L_1=1). op2 as op1 covers [L_2,R_2]. Union: [L_2,R_2] ∪ [b+1,N]: since b ≥ a = L_2, [L_2,R_2] ∪ [b+1,N] = [L_2, N]; missing [1,L_2-1] ✗ (L_2 ≥ 2).
- both op1: missing tail ✗. Both op2: intersection [L_2,R_2]∩[1,R_1] hmm, op2 of op1 covers complement of [1,b] = [b+1,N]; op2 of op2 covers [1,L_2-1]∪[R_2+1,N]. Union misses [L_2, b] which is nonempty (L_2 ≤ R_1 = b and L_2 ≥ 2 > 1 = L_1) ✗.
So -1 for k=2, L_1=1, R_2<N... wait, unless L_2 - 1 ≥ ... hmm we covered all cases → -1. Hmm, but that contradicts my earlier claim? No, earlier claim was cost 3 requires k ≥ 3.

So: can the answer be ≥ 4? We need to force 4. Let's think about the constraints: all intervals contain [a,b], pairwise crossing. Let's think about the head [1, a-1] coverage and tail.

Let's parametrize: to cover [1,N], we need to cover [1,L_k - 1] (head) and [R_1+1, N] (tail) and [a,b].

Sub-case: L_1 = 1 (some op covers position 1 with L=1) — then op1 as op1 covers [1,b]. Or L_1 > 1: then position 1 needs op2 (any op with L ≥ 2 ✓ all ops).

Let's think about a construction aiming for answer 4. We need: using op1's and op2's, the minimum is 4. Hmm.

Let's think about the head [1, L_k-1]: covered by op1's: we need to cover [1, L_k - 1] with intervals [L_i, R_i] (i<k, all with R_i ≥ R_1 ≥ L_k > L_k - 1). So the greedy for the head: from 1: need L_i = 1 → best[1] = R_1 = b → covers [1,b] ⊇ [1,L_k-1] ✓ (since b ≥ a = L_k > L_k - 1). So if L_1 = 1, one op1 covers the whole head!

And the tail [R_1+1,N] = [b+1,N]: covered by op1's: need R_i = R_k for the last part... greedy from b+1: best[b+1] = max R_i with L_i ≤ b+1 = R_k (all ops have L_i ≤ L_k ≤ b+1) → covers [b+1, R_k]. Then if R_k < N, need op2 covering [R_k+1,N]: any op j with R_j ≤ N-1 ✓. So: if L_1 = 1 and R_k = N: cost 2 (op1 op1 + op1 opk). If L_1 = 1 and R_k < N: cost 3 (op1 op1, op1 opk, op2 any j) but need j distinct from the two op1's; if k ≥ 3, fine. If k = 2: cost 3 needs 3 distinct ops but only 2 → then check cost 2 possibilities: we showed -1. Hmm wait, in that case with k=2 and L_1=1, R_2<N: -1.

Hmm, so in the case L_1 = 1, the answer ≤ 3. Let's now consider L_1 > 1 (no op with L=1). Then position 1 needs op2 (any op). So we need at least one op2. Let's think: op2 j covers [1, L_j - 1] ∪ [R_j+1, N]. Since L_j ≥ L_1 ≥ 2, the head part [1,L_j-1] is covered. To cover the head [1, L_k-1] fully we might need L_j ≥ L_k, i.e., j = k, or multiple op2's (max L). Similarly the tail: need op2 with min R, or op1's.

Let's construct: all intervals contain [a,b] = [L_k, R_1]. Suppose L_1 = 2 (no op with L=1). Then position 1 must be covered by op2 → some op as op2. And position N: if R_k = N, then op1 opk covers [a, N]; and [1, a-1] = [1, L_k - 1] needs op2 (L ≥ 2 ✓): so op k as op2 covers [1,L_k-1] but then [L_k, N] needs coverage by other op1's... or op2 for position 1 = some op j ≠ k as op2: covers [1, L_j - 1] ⊇ [1, L_k-1]? Only if L_j ≥ L_k → j = k. So if j ≠ k, the head [1,L_k-1] needs coverage by op1's with L_i ≤ L_k -1: yes all ops i<k have L_i < L_k, and they cover [L_i, R_i] with R_i ≥ R_1 ≥ L_k > L_k-1. So to cover the head [1, L_k -1] with op1's: greedy from 1: no op with L=1 → position 1 uncovered by op1's ✗. So position 1 must be covered by op2 → and to cover the whole head we need... Let's think: we need op2's with max L ≥ (needed) and op1's covering the rest.

So in this sub-case (L_1 > 1): we must use at least one op2 to cover position 1. Actually we need the head [1, L_k - 1] covered; op1's can cover [L_i, R_i] for i<k. The union of op1's covers [L_1, ...]. So positions [1, L_1 - 1] must be covered by op2's: need op2 with L_j ≥ L_1... any op has L ≥ L_1, so op2 j covers [1, L_j - 1] ⊇ [1, L_1 - 1] ✓ (since L_j ≥ L_1). Wait: op2 j covers [1, L_j - 1]; we need [1, L_1 - 1] ⊆ [1, L_j - 1] ⟺ L_1 - 1 ≤ L_j - 1 ⟺ L_1 ≤ L_j ✓ always. So one op2 covers [1,L_1-1].

Hmm, so let's think about the total structure: 
- head [1, L_1 - 1]: covered by op2 (any op with L ≥ L_1, always true) — but only if we use at least one op2, and specifically the max L over used op2's.
- [L_1, a-1] where a = L_k: covered by op1's? Position L_1 covered by op1 op1 ✓ (L_1 ≤ L_1 ≤ R_1 ✓). Actually all positions in [L_1, ...]: op1 op1 covers [L_1, R_1] = [L_1, b]. So [L_1, b] covered by op1 op1 alone. And [1, L_1-1] by op2. So head covered by 2 ops (op1 op1 as op1 + any op as op2). Hmm nice.
- Then [b+1, N] (tail): op1's: greedy from b+1 → R_k → covers [b+1,R_k]. If R_k < N, need op2 covering [R_k+1,N]: op j as op2 covers [R_j+1,N] ⊇ ✓ any j. But j must differ from op1 op1's... 

So total: op1 (op with L=1... wait, in this sub-case L_1 > 1, so op1 op1 = op with smallest L, covering [L_1, b]). Then we need [1, L_1-1] covered by op2 → op j as op2. Then the tail [b+1,N] covered by op1 opk (covering [a, R_k]) and if R_k < N, we need another op2 (or op j's wing covers [R_j+1,N] — yes! op j as op2 covers both [1,L_j-1] and [R_j+1,N]. So op j as op2 covers the head part [1,L_j-1] ⊇ [1,L_1-1] and the tail part [R_j+1,N] ⊇ [R_k+1,N] ✓.

So: op1 op1 as op1 ([L_1, b]), op1 opk as op1 ([a,R_k]), op j as op2 ([1,L_j-1] ∪ [R_j+1,N]). Union: [L_1,b] ∪ [a,R_k] ∪ [1,L_j-1] ∪ [R_j+1,N] = ? We need [1,N]: [1,L_1-1] ✓ (from op2 wing, since L_j ≥ L_1), [L_1,b] ✓, [a,R_k] with a ≤ b ✓ → [1, R_k] covered. [R_k+1,N] ✓ from op2 wing (R_j ≤ R_k). So all covered with 3 ops (if j ∉ {op1, opk} or if j equals one of them... if j = op1 (op with L=L_1) then op1 as op2 covers [1,L_1-1]∪[R_1+1,N] = [1,L_1-1] ∪ [b+1,N]. Then we need [L_1, b] covered by op1's: opk as op1 covers [a,R_k] ⊇ [a,b] but not [L_1,a-1]. Hmm, [L_1, a-1] = [L_1, L_k-1]: need op1's covering it: ops i with L_i ≤ L_k -1 and R_i ≥ ...: op i for i<k covers [L_i,R_i] with R_i ≥ b ≥ a. So we need to cover [L_1, L_k - 1]: greedy from L_1: best = R_1 = b (op with L=L_1) → covers [L_1, b] ⊇ [L_1,L_k-1] ✓ (since b ≥ a > L_k - 1). So that requires using op (L=L_1) as op1 — conflict with using it as op2. Hmm. So then we'd need another op covering [L_1, ...]: ops with L_i ≤ L_1: only op1 (L_1 minimal, all others have larger L). So position L_1 can only be covered by op1 as op1 or op2 with L ≥ L_1+1... op2 j covers [1,L_j-1] ∋ L_1 iff L_j ≥ L_1 + 1, i.e., j ≠ op1 (since L_op1 = L_1 < L_j for j ≠ op1 ✓). So if j ≠ op1, fine.

OK so it seems the answer is at most 3 in these cases too?! Let's re-examine: in the sub-case L_1 > 1: use op1 (min L) as op1, opk (max R) as op1, and op j as op2 for some j ∉ {op1, opk} (if k ≥ 3). If k = 2: ops are op1 (L=L_1, R=R_1=b) and op2 (L=L_2=a, R=R_2). Then we need [1,L_1-1] by op2 wing, [R_2+1,N] by op2 wing, and [L_1,b] by op1 as op1 → that's using op2 as op2 (covering head+tail wings) and op1 as op1 (covering [L_1,b]) → but then [b+1, L_2-1] (if b < L_2-1) hmm b ≥ a = L_2 so b ≥ L_2. And [R_2+1,N]: op2's wing ✓. So coverage: [L_1,b] ∪ [1,L_2-1] ∪ [R_2+1,N] = [1,b] ∪ [R_2+1,N] (since L_2 ≤ b) — need b ≥ R_2 to have full coverage, i.e., R_1 ≥ R_2, but R_1 < R_2 ✗. So [b+1,R_2] uncovered ✗. So with k=2, we'd need 3 ops → -1 or use different combos: e.g., op1 as op1 and op2 as op1: covers [L_1,R_1] ∪ [L_2,R_2] = [L_1, R_2] (since L_2 ≤ R_1); missing [1,L_1-1] and [R_2+1,N] ✗. So k=2 with L_1>1 and R_2<N → -1? Let's verify with an example: L_1=2, so op1 = [2,5], op2 = [3, 8], N = 10. Options: all combos: 
- both op1: [2,8], missing 1, 9,10 ✗
- op1 as op1, op2 as op2: [2,5] ∪ ([1,2]∪[9,10]) = [1,2]∪[2,5]∪[9,10] = [1,5]∪[9,10] missing 6,7,8 ✗
- op1 as op2, op2 as op1: [1,1]∪[6,10] ∪ [3,8] = [1,1]∪[3,10] missing 2 ✗
- both op2: [1,1]∪[6,10] ∪ [1,2]∪[9,10] = [1,2]∪[6,10] missing 3,4,5 ✗
So -1 ✓.

Hmm interesting. So the answer seems to be at most 3?! But wait, let's double check the earlier example: answer 3 there. Can we find answer 4? Let's think harder.

Hmm, wait. I think I need to re-examine the claim "all intervals contain [a,b]" and the resulting structure. Let me re-derive the condition for answer ≥ 3 more carefully:

For answer ≥ 3, we need:
(1) No op with [L,R] = [1,N] (else cost 1).
(2) Not cost 2: no two ops covering everything with 2 ops.

Cost-2 possibilities: 
(a) two op1's: [L_i,R_i] ∪ [L_j,R_j] = [1,N] → either one is [1,N] (excluded by (1)), or L_i=1, R_j=N (or symmetric), and R_i ≥ L_j - 1.
(b) op1 i + op2 j: union = [L_i,R_i] ∪ complement([L_j,R_j]) = [1,N] ⟺ [L_j,R_j] ⊆ [L_i,R_i].
(c) two op2's: union = complement of ([L_i,R_i] ∩ [L_j,R_j]) = [1,N] ⟺ intervals disjoint.

So answer ≥ 3 requires:
(2a) No pair (i,j) with L_i = 1, R_j = N and (R_i ≥ L_j - 1 or R_j ≥ L_i - 1)... careful: op1 i (L_i=1) covers [1,R_i]; op1 j (R_j=N) covers [L_j,N]; union = [1,N] iff R_i ≥ L_j - 1. So the condition to avoid: for all i with L_i=1 and j with R_j=N: R_i < L_j - 1 and R_j < L_i - 1 = 0 → impossible. So if there's an op with L=1 and an op with R=N, then the union of their op1's is [1,R_i] ∪ [L_j,N] which is [1,N] iff R_i ≥ L_j - 1. Since R_i ≥ 1 and L_j ≥ 1... hmm, if R_i < L_j - 1 then those two intervals are disjoint → cost 2 via op2's. So either way, cost ≤ 2 if there's an op with L=1 AND an op with R=N. ✓ (as I said).

(2b) No containment pair [L_j,R_j] ⊆ [L_i,R_i] with i ≠ j. (Note: if i = j, i.e., a single op used as both — not allowed.)
(2c) No disjoint pair.

So for answer ≥ 3: all pairs intersect, no containment (distinct ops), and no (L=1 & R=N) pair.

Given all pairs intersect and no containment: as derived, sorted by L (with ties: if L_i = L_j and R_i ≠ R_j → containment ✗; so all L distinct; similarly all R distinct) → L_1 < L_2 < ... < L_k, R_1 < R_2 < ... < R_k, and R_1 > L_k (needed for pairwise intersection: min R > max L).

Hmm wait, pairwise intersection for intervals sorted by L: intervals i and j intersect iff R_i ≥ L_j (for i<j) — the binding constraint is R_1 ≥ L_k. And no containment: for i<j, need R_j > R_i ✓ (given sorted). And we need R_1 ≥ L_k, i.e., R_1 ≥ L_k. Also strict: R_1 > L_k? If R_1 = L_k, then intervals [L_1,R_1] and [L_k,R_k] share point L_k = R_1 — they intersect ✓ but do they contain each other? [L_1,R_1] ⊆ [L_k,R_k]? Need L_1 ≥ L_k ✗. So it's allowed (touching). So R_1 ≥ L_k.

Also (2a): no op with L=1 and no op with R=N — as shown, if both exist then cost ≤2. So either minL > 1 or maxR < N (or both).

Now let's compute the answer in this restricted setting. Let's denote ops sorted: 1..k with L_1<...<L_k ≤ R_1<...<R_k.

Coverage: we need [1,N] covered. Positions [1, L_1 - 1] can only be covered by op2's (op1's all have L ≥ L_1). Positions [R_k+1, N] can only be covered by op2's.

Let's think about the optimal solution:
- If L_1 = 1 and R_k = N: then op1 op1 as op1 covers [1,R_1], op1 opk as op1 covers [L_k,R_k], and R_1 ≥ L_k so union = [1,R_k] = [1,N] → cost 2. But wait, (2a) says if there's an op with L=1 and an op with R=N then cost ≤ 2 ✓ consistent. So answer ≥ 3 requires minL>1 or maxR<N.

Case A: L_1 = 1, R_k < N. Then:
  - Position 1 and head: op1 op1 as op1 covers [1,R_1] = [1,b] which covers [1,L_k-1] ✓ (since b = R_1 ≥ L_k > L_k - 1).
  - Tail [b+1... wait, we need [R_1+1, N]? No: we need all of [1,N]. Let's think: op1 op1 as op1 covers [1,b]. Then [b+1,N] must be covered: op1's cover up to R_k; so [R_k+1,N] needs op2 (any op j: covers [R_j+1,N] ∋ R_k+1..N? Need R_j + 1 ≤ R_k+1 i.e. R_j ≤ R_k ✓). So use op j as op2 → covers [1,L_j-1] ∪ [R_j+1,N]. And [b+1,R_k] covered by op1 opk as op1 ([L_k,R_k] ⊇ [a,R_k] and a ≤ b ✓ so [b+1,R_k] ⊆ [a,R_k] ✓).
  - So ops: op1 as op1, opk as op1, op j as op2 (j any, but if j ∈ {1, k} we have a conflict). Cost 3 if k ≥ 3 (choose j ∉ {1,k}). If k = 2: ops are op1 and op2(=opk). Then: can we do cost 2? From the analysis: (2a) no (R_k<N); (2b) containment? [L_1,R_1] ⊆ [L_2,R_2]? Need L_2 ≤ L_1 ✗. (2c) disjoint? R_1 ≥ L_2 ✓ not disjoint. So cost 2 not possible → and cost 3 needs 3 ops ✗ → so we need to check: is it feasible at all? Let's see: k=2, L_1=1, R_1=b, L_2 ≤ b, R_2 < N. We need to cover [R_2+1,N] with op2's: op j as op2 covers [R_j+1,N]. If op2 (op index 2) as op2: covers [1,L_2-1] ∪ [R_2+1,N]. Then [L_2, R_2] must be covered by op1's: op1 (index 1) as op1 covers [1,b] ⊇ [L_2, R_2]? Need b ≥ R_2 ✗ (b = R_1 < R_2). Hmm. If op1 (index 1) as op2: covers [1,0]=∅ ∪ [b+1,N]. Then [1,b] needs op1's: op2 as op1 covers [L_2,R_2] ⊉ [1,L_2-1] ✗ (L_2 ≥ 2). So infeasible → -1 ✓ matches my earlier example.
  
  So Case A with k ≥ 2: cost 3? Let's double check whether cost 2 might be possible via some other means... we established cost 2 requires (2a),(2b),(2c) which are all excluded. But wait, (2b) allows [L_j,R_j] ⊆ [L_i,R_i] — with k=2 and L_1=1: is [L_2,R_2] ⊆ [L_1,R_1]? No. Is [L_1,R_1] ⊆ [L_2,R_2]? Need L_2 ≤ 1 ✗. OK.
  
  So Case A (L_1 = 1, R_k < N, k ≥ 3): answer = 3? Hmm, but wait — maybe cost 3 is not always achievable; let me re-verify the construction: op1 (index 1) as op1 covers [1,R_1]=[1,b]. opk (index k) as op1 covers [L_k, R_k]. op j as op2 covers [1,L_j-1] and [R_j+1,N]. Union: [1,b] ∪ [a,R_k] ∪ wings. [1,b] ∪ [a,R_k] = [1,R_k] (a ≤ b ✓). Wings cover [R_k+1,N] (since R_j ≤ R_k → R_j+1 ≤ R_k+1 ✓). And [1,L_j-1] extra. So total [1,N] ✓ cost 3. But hold on: we need j ≠ 1 and j ≠ k, requiring k ≥ 3. Also, is it possible that k=2 but the answer is 3 using... no, only 2 ops exist.

Hmm, so Case A gives answer ≤ 3 (when k ≥ 3), or -1 (when k = 2)? Wait, k=2 with L_1=1 and R_2<N gives -1. What about k=2 with L_1 = 1, R_2 = N? Then op2 has R=N → but (2a) says if there's an op with L=1 and an op with R=N → cost ≤ 2. Indeed: op1 as op1 covers [1,b], op2 as op1 covers [L_2,N], union = [1,N] if b ≥ L_2 - 1 ✓ (L_2 ≤ R_1 = b). So cost 2 ✓.

Case B: L_1 > 1, R_k = N. Then:
  - Position 1 needs op2: op2 j covers [1,L_j-1] ⊇ [1,L_1-1] ✓ (any j).
  - Head [1, L_1 - 1] covered by op2's wing ✓.
  - [L_1, b] covered by op1 op1 as op1 ✓.
  - [b+1, N] = [R_1+1, N]: covered by op1 opk as op1 ([a,R_k]=[a,N], a ≤ b ✓) → covers [b+1,N] ✓.
  - So ops: op1 as op1, opk as op1, op j as op2 → cost 3 if k ≥ 3.
  - k = 2: op1 = [L_1, R_1], op2 = [L_2, R_2=N] with L_1 < L_2 ≤ R_1. Cost 2? (2b) containment: [L_1,R_1] ⊆ [L_2,N]? need L_2 ≤ L_1 ✗. [L_2,N] ⊆ [L_1,R_1]? need N ≤ R_1 ✗. (2c) disjoint ✗. (2a) needs op with L=1 ✗. So cost 2 impossible. Cost 3 impossible (only 2 ops). Feasible? Need position 1 covered → op2's wing: op i as op2 covers [1,L_i-1] ∋ 1 (L_i ≥ 2 ✓). 
    - op1 as op2 (covers [1,L_1-1] ∪ [R_1+1,N]) and op2 as op1 (covers [L_2,N]): union = [1,L_1-1] ∪ [R_1+1,N] ∪ [L_2,N] = [1,L_1-1] ∪ [L_2,N]. Need L_2 ≤ L_1 → ✗ (L_2 > L_1). So missing [L_1, L_2-1] nonempty ✗.
    - op1 as op1, op2 as op2: [L_1,R_1] ∪ [1,L_2-1] ∪ [R_2+1,N] = [L_1,R_1] ∪ [1,L_2-1] ∪ [N+1,N]=... R_2 = N so [N+1,N] = ∅. So = [1,L_2-1] ∪ [L_1,R_1]: missing [R_1+1, N] ✗ (since R_1 < N).
    - op1 as op2, op2 as op1... did that. Both op1: missing 1 ✗. Both op2: [1,L_1-1]∪[R_1+1,N] ∪ [1,L_2-1]∪[N+1,N] = [1,L_2-1] ∪ [R_1+1,N]: missing [L_2,R_1] ✗ (nonempty since L_2 ≤ R_1). 
    So -1.
  So Case B: answer 3 if k ≥ 3, -1 if k=2.

Case C: L_1 > 1 and R_k < N. Then both [1,L_1-1] and [R_k+1,N] need op2's. 
  - Use op2 j: covers [1,L_j-1] and [R_j+1,N]. Need L_j ≥ L_1 (any) and R_j ≤ R_k (any) — so a single op2 covers both [1,L_1-1] and [R_k+1,N] ✓ (since L_j ≥ L_1 → [1,L_j-1] ⊇ [1,L_1-1]; R_j ≤ R_k → [R_j+1,N] ⊇ [R_k+1,N]).
  - Middle: [L_1, R_k] must be covered by op1's excluding j. Hmm: [L_1, R_k]: op1 op1 covers [L_1, R_1] = [L_1,b] and op1 opk covers [a,R_k]. Since a ≤ b, union = [L_1, R_k] ✓. So ops: op1, opk as op1, op j as op2 (j ∉ {1,k} if k ≥ 3) → cost 3.
  - k = 2: op1 = [L_1,R_1], op2=[L_2,R_2] with L_1<L_2≤R_1<R_2<N. Cost 2? shown impossible. Cost 3 impossible. Feasible? Options: 
    - op1 op1 + op2 op1: [L_1,R_2] missing 1 and [R_2+1,N] ✗.
    - op1 op1 + op2 op2: [L_1,R_1] ∪ [1,L_2-1] ∪ [R_2+1,N] = [1,R_1] ∪ [R_2+1,N] — missing [R_1+1,R_2] ✗.
    - op1 op2 + op2 op1: [1,L_1-1]∪[R_1+1,N] ∪ [L_2,R_2] = [1,L_1-1] ∪ [L_2,N] — missing [L_1,L_2-1] ✗.
    - both op2: [1,L_1-1]∪[R_1+1,N] ∪ [1,L_2-1]∪[R_2+1,N] = [1,L_2-1]∪[R_1+1,N] — missing [L_2,R_1] ✗.
    So -1.
  
Hmm, so it appears the answer is always ≤ 3 (when feasible) in this restricted setting?! And in the unrestricted setting (when (2a),(2b),(2c) are violated) the answer is ≤ 2. So the answer is at most 3?!

Wait, that seems surprising. Let me double check with an example: is there an instance where the answer is exactly 3? Yes: my earlier example ([1,5],[2,6],[3,7],[4,8],[5,9], N=10) had answer 3. Let's check against my case analysis: L_1 = 1, R_k = 9 < N=10 → Case A, k=5 ≥ 3 → cost 3 ✓.

Hmm, so the answer ∈ {1, 2, 3, -1}. Interesting! Let me sanity check by trying to construct an answer-4 instance... Based on the above analysis, I believe it's impossible. Let me re-verify the key steps.

Claim: For answer ≥ 3, we need (no disjoint pair) and (no containment pair among distinct ops) and (no op with L=1 and no op with R=N... or rather not both existing).

Wait, I should double check the "no op with L=1 AND no op with R=N" claim. If op i has L=1 and op j has R=N (i≠j), then cost 2 via op1's [1,R_i] ∪ [L_j,N] = [1,N] iff R_i ≥ L_j - 1. If R_i < L_j - 1, then [1,R_i] and [L_j,N] are disjoint → then [1,R_i] ∩ [L_j,N] = ∅ → the two intervals are disjoint → cost 2 via op2's ✓. If i = j: op i has L=1 and R=N → cost 1 ✓.

So yes: if there's an op with L=1 and an op with R=N, cost ≤ 2.

Therefore, for answer ≥ 3: (min L > 1) or (max R < N). Combined with all-pairs-intersect and no containment.

Then I showed the answer is ≤ 3 using: op with min L as op1, op with max R as op1, and any op j as op2 (with j distinct from the other two, requiring k ≥ 3).

Hmm wait, in Case A (L_1 = 1, R_k < N), I need to double check the middle coverage: op1 as op1 covers [1,R_1]; opk as op1 covers [L_k,R_k]. Union [1,R_k] requires R_1 ≥ L_k - 1 ✓ (R_1 ≥ L_k). ✓. Then op j as op2 covers [R_j+1,N] ⊇ [R_k+1,N] ✓ since R_j ≤ R_k. So union = [1,N] ✓.

And we need k ≥ 3 for j ∉ {1,k}. If k=2, the answer is -1 as verified. Hmm, but wait: in case k=2, maybe I should double-check the -1 conclusion more carefully with the general conditions. With k=2: L_1<L_2≤R_1<R_2 (no containment, no disjoint). Cases: 
- L_1 = 1, R_2 = N: then (2a) applies → cost ≤ 2 ✓ (op1 [1,R_1] and op2 [L_2,N], union [1,N] since L_2 ≤ R_1 ✓).
- L_1 = 1, R_2 < N: shown -1 ✓.
- L_1 > 1, R_2 = N: shown -1 ✓.
- L_1 > 1, R_2 < N: shown -1 ✓.
OK. And for k ≥ 3 with (min L > 1 or max R < N) and all intersecting and no containment: cost 3 (or maybe 2 if some other config... but we know cost 2 is excluded by the conditions). So answer = 3.

Hmm wait, but I should double check the case k ≥ 3 where all conditions hold: we claimed cost 3 achievable. But we should also verify that cost 2 is truly impossible under these conditions — yes, by construction of the conditions (answer ≥ 3 requires no cost-2 solution).

So the answer ∈ {1,2,3,-1}. That simplifies things a lot! But hold on. Let me reconsider. Is the analysis airtight? Let me re-examine the claim "for answer ≥ 3, all pairs intersect and no containment".

- If there exist two ops i,j with disjoint intervals: then op2_i ∪ op2_j = [1,N]? op2_i covers complement of [L_i,R_i], op2_j covers complement of [L_j,R_j]. Union misses [L_i,R_i] ∩ [L_j,R_j] = ∅ ✓ → union = [1,N] → cost 2 ✓ (assuming i ≠ j ✓).
- If there exist distinct ops i,j with [L_i,R_i] ⊆ [L_j,R_j]: op1_j covers [L_j,R_j] ⊇ [L_i,R_i]; op2_i covers complement. Union = [1,N] ✓ cost 2 ✓.
- If there's an op with [1,N]: cost 1.
- If there's op i with L_i=1 and op j with R_j=N: as shown cost ≤2.

Great. So for answer ≥ 3: all these fail.

Now with all pairs intersecting: Let a = max L, b = min R. All pairs intersect ⟺ a ≤ b (the two "extreme" intervals [L_a, R_a] and [L_b, R_b] where... hmm, careful: all pairs intersect means for all i,j: [L_i,R_i] ∩ [L_j,R_j] ≠ ∅. This is equivalent to max_i L_i ≤ min_j R_j, i.e., a ≤ b ✓ (since if a > b, the interval with L=a and the one with R=b are disjoint).

No containment among distinct ops: for i≠j, not (L_i ≤ L_j and R_j ≤ R_i). Note: if L_i = L_j and R_i ≠ R_j → containment ✗. If R_i = R_j and L_i ≠ L_j → containment ✗. So all L distinct, all R distinct... unless intervals are duplicates (then containment with distinct ops ✗).

So: sorted: L_{σ(1)} < L_{σ(2)} < ... and R sorted ascending correspondingly (since no containment: for i<j in L-order, need R_i < R_j ✓).

Now the answer: Let's define p = op with min L (L=p=L_1), q = op with max R (R=q=R_k). And a = L of max-L op = L_k, b = R of min-R op = R_1.

Since [a,b] = [L_k, R_1] ⊆ every interval.

Solution construction (k ≥ 3): 
- op p as op1: covers [L_p, R_p].
- op q as op1: covers [L_q, R_q] = [L_q, N or R_k].
- op j as op2 for some j ∉ {p,q}: covers [1, L_j - 1] ∪ [R_j+1, N].
Union: need to verify = [1,N] under condition (min L > 1 or max R < N). Hmm, let's verify in the general case. Let's denote: minL = L_p, maxR = R_q = R_k.

Coverage: [L_p, R_p] ∪ [L_q, R_k] ∪ [1, L_j-1] ∪ [R_j+1, N].

Note L_q = L_k = a ≥ ? and R_p = R_1 = b ≥ a. And L_j ≤ ... any. R_j ≤ R_k.

[L_p, R_p] = [minL, b]; [a, R_k] = [a, maxR]. Since a ≤ b: union = [minL, maxR] ✓ (contiguous!). Then [1, L_j - 1] covers [1, minL - 1] iff L_j ≥ minL ✓ (always, L_j ≥ minL). And [R_j+1,N] covers [maxR+1, N] iff R_j ≤ maxR ✓ (always). 

So the union = [1, maxR] ∪ [maxR+1, N] = [1,N] ✓ — as long as j ∉ {p, q} and we need... wait, we need to double check that j's wing covers [1,minL-1]: op2 j covers [1, L_j - 1]; we need [1,minL-1] ⊆ [1,L_j-1] ⟺ minL - 1 ≤ L_j - 1 ✓ always. Great, so no condition needed on j besides j ≠ p,q. And also if minL = 1, then [1,minL-1] is empty, so j could be anything... but we need j ≠ p,q anyway for the "3 distinct ops" (well, if minL = 1 then position 1 is covered by op p as op1 anyway, so we don't need op j at all!). 

Hmm right: if minL = 1 and maxR = N: then [minL,maxR] = [1,N] → cost 2 (op p and op q as op1) — but this contradicts answer ≥3 conditions (existence of op with L=1 and op with R=N → cost ≤2). So under answer ≥3 conditions, either minL > 1 or maxR < N. In the case minL = 1 and maxR < N: then op p as op1 covers [1,b], op q as op1 covers [a,maxR], union = [1,maxR], and [maxR+1,N] needs op2 j with j ∉ {p,q} → cost 3.

So indeed with k ≥ 3, under the answer≥3 conditions, cost 3 is achievable. 

Hmm, but hold on. What if k = 2 and the answer is ≥ 3? We showed -1 for k=2 in the restricted setting. But let me double check the k=2 case where minL=1 and maxR<N, etc. Actually I did all 4 sub-cases and got -1 each. But wait, I should double check the sub-case L_1=1, R_2<N but maybe L_2 could be... we need all-pairs-intersect: L_2 ≤ R_1 ✓ assumed. And no containment ✓. So the analysis holds: -1.

Hmm, so the answer is in {1,2,3,-1}! Let me now think about how to compute it.

Wait, but I should double check with a brute force mentally on a few examples... Let me re-verify the example with answer 3: ops [1,5],[2,6],[3,7],[4,8],[5,9], N=10. Conditions: all pairs intersect? maxL=5, minR=5 → 5 ≤ 5 ✓. No containment ✓. minL=1, maxR=9<10 → answer 3 ✓ (we verified 3 by hand and 2 is impossible).

Another test: N=10, ops [1,10] → answer 1 ✓.

Another test: sample 1: N=5, ops [2,4],[3,5],[1,4],[2,5]. Check: is there an op with L=1 and R=N? [1,4] has L=1; is there R=5? [3,5] and [2,5] have R=5. So yes → cost ≤ 2. Indeed answer 2 ✓.

Sample 2: [1,5] exists → cost 1 ✓.

Sample 3: N=5, ops [1,3],[2,5]: op with L=1 exists ([1,3]) and op with R=5 exists ([2,5]) → cost 2 ✓.

Sample 4: N=5, ops [1,3],[2,4]: L=1 exists; R=5? no (maxR=4). So not cost≤2 via that. Containment? [1,3] vs [2,4]: no. Disjoint? no (share 2,3). So answer ≥3 conditions... k=2: minL=1, maxR=4<5 → the construction needs 3 ops but k=2 → then check feasibility → -1 ✓ matches!

So the algorithm: 
1. If some op has L=1 and R=N → answer 1 (that op as op1, others op0).
2. Else if cost-2 solution exists → answer 2.
3. Else if k ≥ 3 and (the 3-op construction works, i.e., always under these conditions) → answer 3. Hmm, careful: need to double check that the 3-op construction is valid whenever the conditions of step 3 hold. Let's re-derive: we need at this point: no single op with [1,N]; no disjoint pair; no containment pair; not (exists L=1 and exists R=N). And k ≥ 3.

Construction: p = argmin L, q = argmax R, j = any op ≠ p, q. Then:
- op p as op1: [minL, R_p]
- op q as op1: [L_q, maxR]
- op j as op2: [1,L_j-1] ∪ [R_j+1,N]
Union = [minL, R_p] ∪ [L_q, maxR] ∪ [1,L_j-1] ∪ [R_j+1,N].

We need this to be [1,N]. The wings cover [1, L_j-1] ⊇ [1,minL-1] and [R_j+1,N] ⊇ [maxR+1,N]. And [minL,R_p] ∪ [L_q,maxR] must cover [minL, maxR] — need R_p ≥ L_q - 1, i.e., contiguity. R_p = R of the min-L op; L_q = max L. Is R_p ≥ L_q - 1? Since all pairs intersect: R_p = min R? Not necessarily the min R, but we know minR ≥ maxL = L_q. And R_p ≥ minR ≥ L_q ✓ (since R_p is the R of some op ≥ minR ≥ maxL = L_q). ✓ So [minL,R_p] ∪ [L_q,maxR] ⊇ [minL, maxR] ✓ contiguous. So union = [1,N] ✓.

Wait, but we need minR ≥ maxL: that's the all-pairs-intersect condition ✓.

So the 3-op construction always works when k ≥ 3 and all pairs intersect. But careful: what if k ≥ 3 but some pairs are disjoint (then cost 2 already found) — we handle cost 2 first.

So the algorithm:
1. Check for cost 1: exists op with L=1,R=N → output 1 and that op as op1.
2. Check for cost 2: 
   a. exists distinct i,j with intervals disjoint → op2_i, op2_j.
   b. exists distinct i,j with [L_i,R_i] ⊆ [L_j,R_j] → op1_j, op2_i.
   c. exists i with L_i=1 and j with R_j=N → op1_i, op1_j (verify union: [1,R_i] ∪ [L_j,N] = [1,N] iff R_i ≥ L_j - 1; if not, they're disjoint → case (a) applies. So just check the condition R_i ≥ L_j -1, or fall back to (a)).
   Also: hmm, are there other cost-2 configurations? Let's enumerate all cost-2 solutions:
   - two op1's: union of two intervals = [1,N] → either one is [1,N] (cost 1 case) or one has L=1 and the other has R=N and they overlap or touch (R_i ≥ L_j - 1).
   - one op1 + one op2: [L_i,R_i] ∪ complement([L_j,R_j]) = [1,N] ⟺ [L_j,R_j] ⊆ [L_i,R_i], with i≠j.
   - two op2's: complement([L_i,R_i]) ∪ complement([L_j,R_j]) = [1,N] ⟺ [L_i,R_i] ∩ [L_j,R_j] = ∅, i≠j.
   So the three checks (a),(b),(c) are exhaustive for cost 2 (given cost 1 excluded).
3. Else if M ≥ 3 → answer 3 using the construction. Hmm, wait: but we also need to handle the case M = 2 (k=2) → -1? And what if M ≥ 3 but... the construction always works (given all pairs intersect at this point). Hmm, but careful: at step 3 we know no disjoint pair, no containment pair, no (L=1 & R=N) pair, no full op. Then all pairs intersect → construction works if M ≥ 3. If M = 2 → need to determine feasibility → we showed -1. Hmm, but let me double check the M=2 case in general (not assuming the earlier conditions... at this point we do assume them). Let me re-verify: M=2, ops with intervals I_1=[L_1,R_1], I_2=[L_2,R_2], WLOG L_1 ≤ L_2. Conditions at this point: not (I_1 = [1,N] or I_2 = [1,N]); no disjoint pair → I_1 ∩ I_2 ≠ ∅; no containment → neither contains the other; not (exists L=1 and exists R=N).

We need to show -1 (infeasible). Hmm, let's think: we need to cover [1,N] with 2 ops each with 2 type choices. The union of chosen types:
- op1_1, op1_2: [L_1,R_1] ∪ [L_2,R_2] = [L_1, max(R_1,R_2)] — covers 1 only if L_1 = 1; covers N only if maxR = N.
- op1_1, op2_2: [L_1,R_1] ∪ complement(I_2) = [1,N] ⟺ I_2 ⊆ I_1 ✗.
- op2_1, op1_2: ⟺ I_1 ⊆ I_2 ✗.
- op2_1, op2_2: complement(I_1 ∩ I_2) = [1,N] ⟺ I_1 ∩ I_2 = ∅ ✗.
So feasible only if one of them is [1,N] (excluded) → -1 ✓. But hold on: also need to consider using only 1 op (cost 1) — excluded. So -1 ✓.

But hmm, wait: what about M ≥ 3 but the answer might be 2 via a case I haven't considered... I think the enumeration is complete. But also: what if M ≥ 3 and the answer is 3 but the construction... let me just double check with a potential tricky example.

Example: M=3, ops: [2,3],[3,4],[4,5], N=5. Check: cost 1? no op [1,5]. Cost 2? (a) disjoint pairs: [2,3] & [4,5] disjoint ✓ → cost 2 via op2's: op2[2,3] covers {1,4,5}, op2[4,5] covers {1,2,3} → union {1,2,3,4,5} ✓. So answer 2 ✓.

Example: M=3, ops [1,3],[2,4],[3,5], N=5. Cost 1? no. Cost 2? (a) disjoint: [1,3]&? [2,4] no, [3,5] shares 3 → no disjoint. (b) containment: no. (c) L=1 exists ([1,3]) and R=5 exists ([3,5]) → check R_i ≥ L_j - 1: i=[1,3]
</thinking>

