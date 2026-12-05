<thinking>
We need to determine the minimum number of operations (cost) such that all x_j = 1.

Operations: type 1 sets interval [L,R] to 1. Type 2 sets complement of [L,R] to 1 (i.e., [1,L-1] and [R+1,N]).

We want all to be 1 at end. Note operations happen in order; setting to 1 is monotone (once 1, stays 1 since operations only set to 1). So order doesn't matter. We need a subset S of operations such that the union of their covered sets is [1,N], minimizing |S|. Cost 0 for others.

Each operation type 1 covers [L_i, R_i], type 2 covers [1, L_i-1] ∪ [R_i+1, N].

We can choose which type each chosen operation acts as — wait, but operation type is a choice per operation: for operation i we choose op 0, 1, or 2. So for each chosen operation we can pick either option. So we need: choose a subset S, and for each i in S choose a type, such that union covers [1,N]. Minimize |S|.

Hmm, but note that type 1's covered set [L,R] and type 2's covered set is complement. Note if L=1 and R=N, type 1 covers everything, type 2 covers nothing.

We need min number. Let's think: positions 1 and N. Actually let's think about it as: we need to cover all positions. Let's think greedily.

Note: a type-1 interval can't cover position 1 unless L=1. A type-2 op covers position 1 unless L=1; covers position N unless R=N.

Let me think of the problem as set cover with intervals — minimum number of sets from 2M candidate sets (M intervals of type 1, M complements of type 1) to cover [1,N]. Since type 2 sets are unions of at most 2 intervals, and intervals... minimum set cover with such structure.

Alternative: think about the classic solution. Let me think: answer is 0 if already... no, all zeros initially, so answer 0 impossible unless N... Actually need coverage.

Let's think: we need at least... Let's consider covering [1,N] with chosen sets. Let's think about a simpler characterization.

Key insight: Let's think about the last operation and such. Hmm.

Let me think about it differently. Consider the operations that we use. Type-1 ops cover intervals [L_i,R_i]. Type-2 ops cover prefix and suffix.

Since we need to cover position 1: either use a type-1 op with L=1, or a type-2 op with L≥2. Similarly for N.

Let me think about the structure: Suppose we use some type-2 ops (each covering a prefix [1,L-1] and suffix [R+1,N]) and type-1 ops (intervals). The uncovered region after type-2 ops is [L_max?, ...]. Hmm, actually the prefix union of type-2 ops is [1, max(L_i - 1)] over used type-2 ops (with L_i ≥ 2 to be useful... if L=1 prefix empty). Similarly suffix union is [min(R_i+1), N].

Then the remaining gap is [maxPrefix+1, minSuffix-1] which must be covered by type-1 ops. So we need to cover interval [a, b] where a = maxPrefix+1, b = minSuffix-1, using type-1 intervals, where those intervals must satisfy L_i ≥ a and R_i ≤ b? No — they can extend beyond, that's fine (overcovering is fine). We just need the union of chosen type-1 intervals to cover [a,b].

So: minimize (#type2 ops used + #type1 ops used) where type-2 ops determine the reduction of gap.

Let's denote we choose a set T of type-2 operations. Let p = max over T of (L-1) (prefix reach), s = min over T of (R+1) (suffix start). Note: only the max L and min R matter, so we only need to consider a single type-2 op for the prefix and one for the suffix (possibly the same op, giving both). Hmm, using two different ops: one with large L (but maybe small R) and another with small R. Actually a type-2 op with large L: prefix [1,L-1], suffix [R+1,N]. If we use op A with big L and small R, its suffix [R+1, N] is huge — that could already cover a lot! Wait, R small means suffix starts early, covering most of the array. Hmm, so op with R = 1 covers suffix [2,N] and prefix empty (if L=1... if L=1, R=1: prefix empty, suffix [2,N]).

So the coverage of type-2 op = [1,L-1] ∪ [R+1,N]. So using a type-2 op gives good coverage when L small or R large.

So the total uncovered from type-2 ops: we need to consider max prefix reach P = max(L_i-1) and min suffix reach... careful: coverage of suffix is union of [R_i+1, N], which is [min_i(R_i+1), N]. So gap = [P+1, S-1] where P = max L_i - 1 over T, S = min R_i + 1 over T. Then need to cover gap [P+1, S-1] with type-1 intervals.

Cost = |T| + (#type-1 ops to cover [P+1, S-1]).

Since only max L and min R matter, the optimal T has size at most 2, but actually if |T| = 2, we could take the two ops... but we want min cost, so T size 0, 1, or 2. Hmm, but for a given T of size 2, we get P from one and S from the other. But is it ever better than size 1? Possibly: e.g., op with huge L but tiny R... but then that op's suffix covers [R+1,N] = huge, so gap is small anyway. Let's think: for a single op i, coverage [1,L_i-1] ∪ [R_i+1,N], gap = [L_i, R_i] — which is exactly the type-1 coverage of the same interval. Interesting! So using op i as type 2 leaves gap exactly [L_i, R_i], and using it as type 1 covers exactly [L_i, R_i]. So it's symmetric.

For T with 2 ops i,j: gap = [max(L_i,L_j), min(R_i,R_j)-1]. That's the intersection of the two intervals intersected... gap = intersection [max L, min R] region. Hmm, that's like intersection, which is smaller coverage-wise... wait coverage is bigger: coverage = [1,N] minus [maxL, minR - 1]. With 2 ops as type 2 we cover everything except the intersection of the two intervals (roughly). Cost 2. Whereas with 1 op as type 1 we cover just one interval, cost 1. So 2 type-2 ops only helps when the intersection is small and coverable cheaply by type-1 ops, or when it's empty (then cost 2 total, but could cost 1 with... no if intersection empty, then one op alone can't cover everything? If intersection empty, then two type-2 ops cover everything with cost 2; but maybe one op covers everything? Op i as type 2 leaves gap [L_i, R_i] nonempty always (since L≤R). Op i as type 1 covers only [L_i,R_i] ⊆ [1,N], so covers everything only if L=1,R=N. So cost 2 needed in that case.)

So generally: min over (t2ops T, t1ops) of |T| + |type1 needed|.

Let me formalize. Let me define the answer computation:

Case A: no type-2 ops. Then need type-1 intervals covering [1,N]. Since each covers a contiguous interval, and union must cover [1,N]: classic — need an interval with L=1 (covering [1, r1]) and then greedily chain. Min number of intervals to cover [1,N] with intervals. Standard greedy. But careful: intervals must include position 1: need one with L=1. Then greedy.

Case B: use exactly one type-2 op i: gap [L_i, R_i] must be covered by type-1 ops (only ones that fit... actually any type-1 ops, they cover what they cover; we need [L_i,R_i] ⊆ union). Cost 1 + minCover([L_i,R_i], type1 intervals) where minCover uses all type-1 intervals (all M intervals available as type-1 options, including i itself).

Hmm wait but note that using op i as type-1 and others... Let's think in a cleaner way.

General: choose subset of ops to be type 1: S1, giving intervals I. Choose subset type 2: S2. Coverage = (∪_{i∈S2} ([1,L_i-1]∪[R_i+1,N])) ∪ (∪_{i∈S1} [L_i,R_i]) = [1,N].

Let P = max_{S2}(L_i-1) (0 if empty), Q = min_{S2}(R_i+1) (N+1 if empty). Gap = [P+1, Q-1]. Need [P+1,Q-1] covered by ∪ S1.

Cost = |S1| + |S2|.

Since only max L and min R matter for S2, and using more than 2 in S2 is never beneficial beyond... hmm, could S2 = 3 give better gap than 2? Gap = [max L over S2, min R over S2 - 1]. Adding more ops can only increase max L and decrease min R, thus shrinking gap. But if 2 ops give P and S, and the max-L op and min-R op are distinct, a third op could... no, gap determined by two ops: one achieving max L and one achieving min R (could be the same op). So S2 of size ≥2: gap = [maxL, minR -1] where maxL from some op, minR from some op; both from 2 ops (or 1). So effectively we consider: S2 = ∅ (gap [1,N]), S2 = {i} (gap [L_i, R_i]), S2 = {i,j} (gap [max(L_i,L_j), min(R_i,R_j)-1]) — cost 2. Since for cost 2, we could also just note that using {i,j} as type 2 with gap = intersection region.

Alternatively: consider S2 = {i} where i is the op with max L, then gap from that alone is [L_i, R_i] ⊇ [maxL, minR -1]... So using {i} with cost 1 + cover([L_i,R_i]) vs {i,j} cost 2 + cover([maxL, minR-1]) ⊆ [L_i, R_i]... hmm, cover of smaller region might need fewer type-1 ops. E.g., cover([L_i,R_i]) needs 1 op (i itself as type1) → total 2. And cover(smaller region) might need 0 ops if gap empty → total 2. Equal. If gap needs 1 type-1 op, also 2. So |S2|=2 never beats |S2|=1? Let's check: with S2={i}, cost 1 + c([L_i,R_i]) where c(region) = min # type-1 intervals to cover region. With S2={i,j}, cost 2 + c([maxL,minR-1]) and [maxL, minR-1] ⊆ [L_i,R_i] ⊆ [L_j,R_j]. Hmm, c of the intersection could be smaller than c([L_i,R_i])? c([L_i,R_i]) ≤ 1 (using interval i itself? interval i covers [L_i,R_i] exactly). So cost with S2={i,j} is ≥ 2, and cost with S2={i} is ≤ 2. So |S2|=2 never strictly better. Good.

So we only need: min over:
- 0 type-2 ops: cost = c([1,N]) where c = min number of intervals (all M intervals usable as type-1) to cover [1,N].
- 1 type-2 op i: cost = 1 + c([L_i, R_i]).

Answer = min of these. If infinite → -1.

Now c([a,b]) = minimum number of intervals from the given list to cover [a,b]. With intervals available: all M intervals (each op can be type 1). But careful: if we choose op i as type 2, can we still use op i as type 1? No! Each operation is used exactly once — one op per operation. So if op i is used as type 2, it can't also be type 1. But since using it as type 2 gives coverage [1,L_i-1]∪[R_i+1,N] and using as type1 gives [L_i,R_i] — in the case S2 = {i}, the type-1 set covers [L_i,R_i], and we need those type-1 ops among the other M-1 ops. So c([L_i,R_i]) should exclude interval i itself. Hmm, but that only matters in edge cases. Let's be careful.

Let me define f(a,b, excluded set) = min number of type-1 intervals (from ops not used as type 2) to cover [a,b].

Case S2 = ∅: need cover [1,N] with all M intervals.
Case S2 = {i}: need cover [L_i,R_i] with all intervals except i. But note interval i is [L_i,R_i] itself which perfectly covers [L_i,R_i] with 1 op. Excluding it, the min might be 2 or more. Hmm. Actually c([L_i,R_i]) using other intervals — but any interval j with L_j ≤ L_i and R_j ≥ R_i covers it fully (1 op). Otherwise need more.

Hmm, so overall the answer is at most 2 in many cases... Let's think about what the answer can be. Answer 1: need a single op covering everything: op i with L_i=1, R_i=N (type 1), or L_i=1 & R_i = N as type 2? type 2 covers everything iff L_i - 1 = N... no, prefix [1,L-1] and suffix [R+1,N] cover everything iff there's no gap, i.e., R+1 ≤ L, impossible since R ≥ L. So type 2 never covers everything. So answer 1 only when some op has L=1,R=N. Then answer 1.

Otherwise answer is ≥2 (if achievable at all). Given constraints (N up to 1e6, M up to 2e5), we need an efficient algorithm.

So compute:
- cost0 = min number of intervals to cover [1,N] (all M available).
- cost1 = min over i of (1 + min # intervals from ops ≠ i to cover [L_i,R_i]).

Answer = min(cost0, cost1). If cost0 = INF and cost1 = INF → -1.

Hmm, but wait: cost1 requires computing for each i the min cover of [L_i,R_i] excluding i, which for M=2e5 intervals each is expensive if done naively. But note: min cover of [L_i,R_i] using all intervals: Let g(a,b) = min # intervals to cover [a,b] using all intervals. Then excluding i: g_excl ≥ g and g_excl ≤ g+1 (since we could use interval i plus one more, or if g=1 using i alone, then excluding i we need... hmm). Actually g_excl(i) ∈ {g, g+1} roughly? Let's think: min cover using all = g. If the optimal cover doesn't include i, then g_excl = g. Else all optimal covers include i, then g_excl ≥ ... at most g+1? Hmm, we can take optimal cover of size g which includes i, replace i with... nothing, but then need another to cover [L_i,R_i]... Hmm.

But actually, do we need cost1 at all? Let's reconsider. cost0 uses S2=∅: cover [1,N] with type-1 intervals. cost1 uses S2={i}.

Hmm, maybe there's a simpler characterization of the known solution to this problem. This looks like AtCoder problem... "There is an integer sequence" ... Let me recall: ABC? ARC? This is ARC ... Hmm. Possibly "AGC" or "ARC 118 ..." Let me think: The answer structure: I recall a problem where answer is at most 2? Let's think more.

Actually wait. Let's reconsider: is it ever needed to use more than 2 operations? Let's see, in case S2=∅, cost0 could be large (e.g., many intervals needed to cover [1,N]). Example: N=1000000, intervals each covering small chunks. Then cost0 could be big. So no, cost can be large.

But hold on: we also could use type-2 ops to cover the ends cheaply. E.g., N large, ops: one op with L=2, R=100 (covers everything except [2,100] when used as type 2), and many small ops to cover [2,100]. With S2={i}: cost 1 + cover([2,100]). With S2=∅: need cover [1,N] including positions 1 and N — need ops with L=1 and R=N. So the type-2 option matters.

So general: answer = min(cost0, min_i (1 + g_excl_i(L_i, R_i))).

Hmm, we need to compute min over i of g_excl(L_i,R_i). Let's think about how to compute g(a,b) = min number of intervals to cover [a,b] — a greedy: sort intervals by L; standard interval covering: start at position a, pick interval with max R among those with L ≤ current position... Standard: greedy covering [a,b] with intervals: cur = a; count=0; while cur <= b: among intervals with L ≤ cur, choose max R; if maxR ≤ cur... (intervals are closed integer intervals; to cover [cur, b], choose interval with L ≤ cur and R maximal; if R >= cur+1 then progress; if R >= b done). Careful with integer points: [cur, b] means points cur..b. Choose interval with L ≤ cur, R max. New cur = R+1.

But for each i, excluding one interval, this greedy is O(M) each → too slow (2e5 * 2e5).

Hmm. Let's think differently — maybe there's a smarter characterization.

Let's think about the structure of the answer. Claim: the answer is at most... hmm no.

Let's reconsider the problem: maybe we can restrict S2 to size ≤ 1 and think of the overall problem as: choose S2 ⊆ {0 or 1 op} and then cover remaining gap with type-1 intervals greedily. So the answer = min(cost0, 1 + min_i g_excl_i).

Now, computing min_i g_excl_i efficiently. Alternative formulation: think of covering. Let's think about what g(L_i,R_i) is: the min number of intervals to cover [L_i,R_i].

Note that we can compute the greedy for a specific query [a,b] in O(log M) with a segment tree / sparse-table-like structure: max R over intervals with L ≤ cur, and need to do binary searches. But number of greedy steps could be up to O(M) per query. Hmm.

Alternative idea: Since only the best few matter, maybe the answer is small. Let's think: the total answer K. We have K ops. In S2 = ∅ case, we cover [1,N] with K intervals — requires an interval starting at 1 and one ending at N.

Hmm, let's think about an alternative approach: think of the problem as: we need to cover [1,N]. Let's consider positions 1 and N specifically. Options for covering position 1: an op with L=1 used as type 1, or an op with L≥2 used as type 2. Similarly for N.

Hmm, let me search memory: This is AtCoder ARC 137? Or "ABC 253"? Hmm. Let me just think about a solution.

Let's think about the structure more concretely with a cleaner model:

We need union coverage. Let's define for the answer computation:

Option 1 (no type-2): minimum number of intervals covering [1,N].
Option 2 (type-2 = op i): 1 + minimum number of intervals covering [L_i, R_i] (excluding op i).

For option 2, note that op j covers [L_i,R_i] entirely if L_j ≤ L_i and R_j ≥ R_i. Define the "dominating" condition. Let's think about the min cover of [L_i, R_i] with intervals not equal to i.

Hmm, here's a thought: maybe option 2 is only worth considering with a small number of candidates? Like the op i that maximizes L_i, or... Hmm.

Alternatively, think of the whole problem as a shortest path / greedy over the "gap" structure.

Alternative approach: Let's think about it as: we choose type-2 ops T (|T| ≤ 1 effectively... we showed |T| ≥ 2 never helps strictly; but wait, is that argument fully right? We compared cost 1 + c([L_i,R_i]) with c([L_i,R_i]) ≤ 1 always (using interval i itself as type 1). But if i is used as type 2, we can't use it as type 1. So 1 + c_excl([L_i,R_i]) might be 3 while 2 + c([maxL, minR-1]) might be 2. Hmm! Let's check: S2 = {i,j}, gap = [maxL, minR - 1]. To cover gap with type-1 ops. If gap empty, cost 2. Compare with option S2={i}: 1 + c_excl_i([L_i,R_i]) where c_excl_i could be large (e.g., 3). So indeed |T|=2 can be better. Ugh. So need to handle general T.

Wait, but if gap empty means [maxL, minR-1] empty means maxL > minR - 1, i.e., maxL ≥ minR. Then intervals i and j: L_i or L_j = maxL ≥ minR = R_j or R_i... So intervals [L_i,R_i] and [L_j,R_j] with maxL ≥ minR. Hmm, e.g., i = [1,5], j = [3,10] with N=10: maxL = 3, minR = 5, gap = [3,4] nonempty. Take i=[1,3], j=[2,10], N=10: maxL=2, minR=3, gap=[2,2], cost 2+1=3. Hmm. To get gap empty we need maxL ≥ minR: e.g., i=[2,3], j=[3,4]: maxL=3, minR=3 → gap=[3,2] empty → cost 2 covers [1,N]? Coverage: op i as type 2 covers [1,1]∪[4,N]; op j as type 2 covers [1,2]∪[5,N]. Union = [1,2]∪[4,N], missing 3! Hmm, that contradicts. Let me recompute: P = max(L-1) = max(1, 2) = 2, so prefix = [1,2]. Q = min(R+1) = min(4,5) = 4, suffix = [4,N]. Gap = [3,3]. I made an error: gap = [P+1, Q-1] = [max(L)-1+1, min(R)+1-1] = [maxL, minR]. Let me redo: P = max_i (L_i - 1) = maxL - 1. Q = min_i (R_i + 1) = minR + 1. Gap = [P+1, Q-1] = [maxL, minR]. Nonempty iff maxL ≤ minR, i.e., intervals intersect. OK so my earlier claim was wrong; gap = [maxL, minR] (when intersecting). Good, so gap = intersection [maxL, minR] of the intervals. So with S2={i,j}, gap = intersection.

So the cost with T = {i} is 1 + c_excl_i([L_i,R_i]), and c([L_i,R_i]) = 1 using i itself, so 1 + c_excl_i ≥ ... and with T = {i,j}: 2 + c([maxL,minR]) where [maxL,minR] ⊆ [L_i,R_i]. So 2 + c(intersection) vs 1 + c_excl_i([L_i,R_i]). Since c(intersection) ≤ c([L_i,R_i]) = 1 (using i), we have 2 + c(intersection) ≤ 3. And 1 + c_excl_i ≥ 1. So if c_excl_i([L_i,R_i]) ≤ 2, then T={i} is at least as good. If c_excl_i ≥ 3, then T={i,j} might give 2 or 3.

OK so we need a general algorithm. Let's think about the general structure.

Full problem: minimize |T| + (min # type-1 intervals to cover gap [maxL(T), minR(T)]), where gap is [1,N] if T=∅.

Hmm, this is getting complex. Let me think about it from a different angle: a cleaner way to think.

Think of the final requirement: for each position p, either some type-1 op with L ≤ p ≤ R covers p, or some type-2 op with (L > p or R < p) covers p.

Alternative: think in terms of "for each op, choose type". Let's think about a DP over sorted structure? Hmm.

Let's think about known solutions. This problem: I believe it's AtCoder ARC 148 or ... "Set Intervals"? Hmm. Let me think about the sample: N=5, ops: [2,4],[3,5],[1,4],[2,5]. Answer 2 with ops "2 0 1 0": op1 as type 2 covers [1,1]∪[5,5]; op3 as type1 covers [1,4]. Union all. Cost 2. Alternatively cost 2 could be: cover [1,N] with type-1: need L=1: only op3 [1,4], then need to cover 5: ops with L ≤ 5 and R ≥ 5: op2 [3,5]. So cost 2 also ("0 1 1 0"). Both work.

OK let's design an algorithm.

Observation: The answer is at most... can it be large? Yes potentially. But let's think about whether the answer can be reduced to considering |T| ∈ {0,1} plus special handling... Hmm.

Let's think again. Let's define things in terms of "which ops to use as type 2" but realize that for T with |T| ≥ 1, only two ops matter: one for max L and one for min R. But we could have |T| = 2 and cost 2 + c(intersection). And |T| = 1 with cost 1 + c_excl. Hmm.

Alternative reformulation: The total cost is the number of ops used. Let's think about it as: we choose k ops total; we want the minimum k. For a given k, is it feasible? Feasibility check: choose k ops and assign types so union = [1,N].

Feasibility for given k: Let's think — we need to cover [1,N]. Suppose we use j type-2 ops and k-j type-1 ops. The type-2 ops reduce the gap to [maxL, minR] (over chosen type-2 ops). Then type-1 ops must cover that gap.

Hmm, I think a cleaner approach: think of it as an "interval stabbing/covering" DP.

Let me think about a simpler sufficient structure. Claim: There's an optimal solution where the set of type-2 ops used has size ≤ 2 and one of them is "the op with max L" and other "op with min R". Moreover... hmm, still need min-cover computation for a specific interval query.

Alternative: think about the problem as covering [1,N] and note that the answer K satisfies: either K covers everything with type-1 only, or type-2 involved. Let me think about upper bound structure of optimal solution: In an optimal solution, we could think of the type-1 ops as needed to cover a contiguous region (the gap), and the type-2 ops cover outside.

Let me consider a different tactic: think about a greedy/DP: sort ops by L. Hmm.

Let me reconsider: maybe there's an even simpler characterization. Let's think about when the answer is -1: when impossible. E.g., sample 4: ops [1,3],[2,4]. Position 1 must be covered: op1 has L=1 so type 1 covers [1,3]; op2 as type 2 covers [1,1]. Position 5 must be covered: no op has R=5, and type-2 with R<5: op1 as type2 covers [5,5], op2 as type2 covers [5,5]. So we need... let's see: using op1 as type 2 covers [2? no L=1 so prefix empty], suffix [4,5]. Using op2 as type 2 covers [1,1] and [5,5]. Both ops as type 2: coverage [1,1]∪[4,5]∪[5,5] = [1,1]∪[4,5], missing 2,3. Alternatively op1 as type1: [1,3], op2 as type1: [2,4] → [1,4], missing 5. Op1 type1 + op2 type2: [1,3]∪[1,1]∪[5,5] missing 4. Op2 type1 + op1 type 2: [2,4]∪[4,5] missing 1. So indeed -1. OK.

Now think about the algorithm computationally. N up to 1e6 (so O(N) is fine, but M up to 2e5 and O(N*M) too big; O(N log N) or O((N+M) log) fine).

Idea: For the min-cover computations, we can use a "greedy covering with maxR" approach where we precompute for each starting point the best interval. But per query it's O(#steps) which could be O(M). Total O(M * steps) too slow in the worst case? Hmm, but maybe we can bound: for option T={i}, gap = [L_i,R_i]. Hmm.

Let me think about the structure of an optimal solution more cleverly to reduce the search space.

Key realization attempt: Let's think about what the answer looks like. Let's denote by A = min # type-1 intervals to cover [1,N] (INF if none). Let's think about the optimal solution's structure:

If the optimal solution uses type-2 ops, then exactly the "gap" is covered by type-1 ops. The gap is [maxL, minR] where maxL, minR over type-2 ops. Note the type-2 ops cover everything outside.

Now here's a thought: consider the optimal solution with type-2 set T (nonempty) and type-1 set S1 covering gap G = [maxL(T), minR(T)]. Total = |T| + |S1|.

Claim: We can assume |T| ≤ 2 and specifically we can pick T = {i} (single) or {i,j}. And moreover for the case |T|=2, the gap is the intersection [maxL, minR] and |S1| intervals cover it. Hmm.

Alternatively, think of it as: total ops = number of type-1 + number of type-2. Let's parametrize by the gap interval [a,b] (with a = maxL over T, b = minR over T, or a=1,b=N if T empty), and then cost = minT(|T|) + minCover([a,b]) with ops not in T. Since minT given (a,b) is: 0 if a=1,b=N; else 1 if exists op i with L_i = a... hmm, we need existence of an op i with L_i = a (for T={i}, gap would be [L_i,R_i], so b=R_i) — so T={i} forces gap = [L_i,R_i]. T={i,j} gives gap = [max(L_i,L_j), min(R_i,R_j)].

Simplify: cost = min over i of [1 + minCover_excl_i(L_i,R_i)] and [2 + minCover([maxL,minR]) for pairs] and [minCover([1,N])].

Hmm, pairs: gap = intersection [maxL, minR] which is a subinterval of both. For a pair (i,j) with intersecting intervals, gap = [max(L_i,L_j), min(R_i,R_j)]. To minimize 2 + minCover(gap): we want a small gap, ideally empty-ish (small), so we want intervals whose intersection is small. Hmm, this is like: pick two intervals with the "smallest intersection"? Not exactly — we want minCover(gap) minimal, and since minCover(gap) ≥ 0 with 0 iff gap empty (impossible when intersecting... gap = [maxL, minR] nonempty iff maxL ≤ minR which holds when intersecting; if disjoint, gap = [maxL, minR] with maxL > minR = empty, and then cost 2 covers everything).

So: if there exist two disjoint intervals among the ops, answer ≤ 2. Also answer ≤ 1 if some op is [1,N] as type 1.

Hmm OK. Let's just try to find the intended solution. Let me think about the problem source: I think this is AtCoder "ARC 137 E"? Hmm no. Let me think about the constraints: N ≤ 1e6, M ≤ 2e5. This suggests an O((N+M) log) or O(M log M + something like sorting) solution, or O(N + M).

Maybe the intended solution: The answer is min over a small set of cases. Let's think about it as a 2-SAT-like or "choose for each op" problem... Actually here's an idea: think of the problem greedily as a shortest-path on "the covered prefix".

Alternative approach: Let's think about which positions are hard. Position 1 needs: some op with L=1 as type1, or some op with L≥2 as type2. Position N needs: some op with R=N as type1, or some op with R≤N-1 as type2.

Hmm, let me think about a cleaner formulation: Let's define for the solution the set of type-1 intervals. Their union U must contain [1,N] \ (coverage of type-2 ops). 

Honestly, maybe simplest: brute force over a limited number of "structural cases" and implement min-cover queries efficiently with a data structure, being careful about complexity.

Let me think about the total number of distinct "interesting" configurations:

Case 0: T = ∅. Cost = minCover([1,N], all ops).
Case 1: |T| = 1: cost = 1 + minCover([L_i,R_i], ops ≠ i) for each i. → need efficient.
Case 2: |T| = 2: cost = 2 + minCover([maxL, minR], ops ≠ i,j).

For case 2, note that if the intersection is small, minCover is small. Specifically, we can consider: answer ≤ 2 whenever there are two ops whose intervals are disjoint (or more precisely minCover of intersection is 0, i.e., intersection empty). Also answer ≤ 3 when we can cover the intersection with 1 interval (i.e., some op k covers the intersection). Hmm.

Also case 1 with minCover([L_i,R_i], ops≠i) = 1 means there's an op j ≠ i with L_j ≤ L_i, R_j ≥ R_i (j dominates i).

This is getting complicated. Let me think about whether case 1 and case 2 can be simplified.

Observation: In case 1 (T = {i}), the gap is [L_i, R_i]. minCover(gap, ops ≠ i). Let's define D_i = set of ops j ≠ i that dominate... Hmm.

Alternatively, think about the union coverage differently: Let's define the problem as: choose types. Equivalent: each op i contributes either interval [L_i,R_i] or "all except [L_i,R_i]". We need union = [1,N].

Let's think of it as a covering problem and use the following greedy insight: The optimal solution — think about position 1. It must be covered. Two ways. Hmm, maybe a DP: process positions left to right? The type-1 intervals covering the gap and type-2 covering ends...

Alternative clean approach: Let's think of the answer as: minimal k such that there's a valid assignment. For a fixed k, feasibility: hmm.

New idea: think about it as a 2-coloring/covering where we can decouple. Let's define: the solution is valid iff for every position p, covered. Consider the "gap" G determined by T. Let's think of choosing T to minimize |T| + minCover(gap).

Since only max L and min R matter, let's define: for a candidate "prefix-reach" a-1 = maxL (i.e., gap starts at a) and "suffix-reach" b = minR (gap ends at b): we need T to include an op with L = a (max L = a, so all ops in T have L ≤ a, one has L = a) and an op with R = b (all in T have R ≥ b, one has R = b). Cost |T| ≥ 1. If a single op i has L_i = a and R_i = b then gap = [a,b] with T = {i}, cost 1. Otherwise need 2 ops: cost 2.

So: answer = min over pairs (a,b) with a ≤ b+1 ... of [w(a,b) + minCover([a,b])] where w = 0 if a=1 and b=N; 1 if exists op with L=a,R=b; 2 if exists ops i,j with L_i=a, R_j=b (i≠j allowed? if i=j then w=1 case) ... plus minCover excluding used ops. Ugh, the "excluding" complication.

Hmm, the exclusion: if T = {i} and gap = [L_i, R_i], and minCover uses op j to fully cover, fine. The exclusion only matters when the only interval covering [L_i,R_i] is i itself. Then minCover_excl ≥ 2 (need two ops whose union covers [L_i,R_i]).

Hmm, let's simplify: since answer ≤ 2 cases matter most, let's think about upper bounds:

Let's compute:
- ans0 = minCover([1,N]) with all ops.
- For each i: ans1_i = 1 + minCover_excl_i([L_i,R_i]).
- For each pair with disjoint intervals: 2.

We want the min. Since ans1_i ≤ ... hmm.

Let me bound: is ans = min(ans0, min_i ans1_i, 2·[exists disjoint pair]) enough? And are pairs with intersecting gap ever better than the others? Pair cost = 2 + minCover(gap, excl) ≥ 2. And 2 is achievable if disjoint pair exists. If intersecting pair with minCover(gap)=0 — impossible since gap nonempty when intersecting (gap = [maxL,minR] with maxL ≤ minR). So pair cost = 2 + minCover ≥ 3, but only minCover(gap)=... hmm wait, could minCover(gap) be 0? gap = [a,b] with a ≤ b, nonempty, so needs ≥ 1 interval. So pair cost ≥ 3.

Meanwhile, consider the pair (i,j) with intersecting intervals: gap = [maxL, minR] ⊆ [L_i, R_i]. So minCover_excl_i([L_i,R_i]) ≤ 1 + minCover(gap) (use op i to cover the part outside gap... no wait, we need to cover [L_i,R_i] which includes the gap plus two side parts; op i covers all of [L_i,R_i] but i is excluded). Hmm, so minCover_excl_i([L_i,R_i]) ≤ minCover(gap) + (number of extra intervals to cover [L_i,maxL-1] and [minR+1,R_i]). Not directly bounded.

OK, let's take yet another approach: maybe think about the answer as at most 2 or so in a "clean" reformulation. Hmm, wait. Let me reconsider the problem. Maybe I'm overcomplicating: perhaps the intended solution is simpler because of a key insight.

Key insight attempt: Since operation 2 with interval [L,R] covers everything outside [L,R], and we need all covered, consider: total cost K. Let's think about the positions covered... 

Alternative insight: Let's define y_j = 1 - x_j (which positions are still 0). Operation 1 on [L,R]: y_j = 0 for j in [L,R]. Operation 2: y_j = 0 outside [L,R].

Hmm. Let's think about the problem from the perspective: we want to think about the final answer being small typically. Let's think: is the answer always ≤ 2 if achievable? Sample 3: N=5, ops [1,3],[2,5]: answer 2. Sample 1: answer 2. Sample 2: answer 1. Hmm, all ≤ 2. But consider N=10, ops: [1,1],[2,2],...,[10,10]? Then answer: type-1 each op → cost 10. Type-2 for op [1,1]: covers [2,10]; op [10,10] type 2 covers [1,9]. Cost 2! Great. So type-2 ops can be efficient.

Consider N=10 and ops: [3,3],[3,3],...? Then never covers 1 or 10... impossible.

Consider: ops = [2,9] repeated 3 times, N=10. Then type-2 on one: covers [1,1]∪[10,10]. Need to cover [2,9] with type-1: use another [2,9] → cost 2. Yes.

Now, is there a case where the answer is 3? Let's construct: N=10. Ops: A=[1,4], B=[5,8], C=[9,10]? Then type-1 all three covers [1,10], cost 3. Alternatively type-2 A covers [5,10], type-1 B covers [5,8], type-2 C covers [1,8] → union [1,10] with cost 3 too. Can we do 2? Need 2 ops covering [1,10]: options: pairs: A(as1)[1,4] ∪ B(as1)[5,8] = [1,8] no. A as2 [5,10] ∪ B as1 [5,8] = no. A as1 [1,4] ∪ C as1 [9,10]: missing. C as 2 [1,8] ∪ A as 1 [1,4] = [1,8] missing 9,10. C as2 [1,8] ∪ B as1 [5,8] no. Hmm, [1,4]∪... nothing covers 5-8 with 1. So answer 3. Good, so answers can be 3+.

Can answer be large? Let's see: ops A_i covering chunks: N = 9, ops: [1,3],[4,6],[7,9] → answer 3 (type-1 all). Or type-2 [1,3] covers [4,9], type-2 [7,9] covers [1,6] → union all, cost 2! Nice. Hmm.

So to force large answer, we need ops that are "central" so type-2 is bad. E.g., N=9, ops [2,8],[2,8],[2,8] → type-2 covers [1,1],[9,9], gap [2,8], type-1 covers with 1 more: cost 2. Hmm.

Try: N=100, ops: 50 ops each [10,90] with different sub-chunks? Like ops [10,20],[21,30],...? Then type-1: 50 ops needed? Let's see, to cover [1,100] with type-1: need op with L=1 — none. So type-1 only fails. Type-2: any op as type-2 covers [1,9]∪[91,100]; gap = [10,90] needs covering by type-1 ops: chunks [10,20],...,[81,90] — that's 9 ops to cover [10,90]. So cost 10. Alternatively two ops as type-2: e.g., [10,20] as type2 covers [1,9]∪[21,100], gap = [10,20]... cost 2 + cover... hmm that's not better. What about ops [10,50],[51,90],[10,50],[51,90],...? Hmm.

Let's construct large answer: N=1000, ops: intervals all within [100,900], specifically partitioning [100,900] into chunks: [100,200],[201,300],...,[801,900] → 9 ops. Answer: type-2 of any op covers [1,99]∪[901,1000]; gap = [L_i,R_i] = one chunk; then need to cover that chunk: 1 more op (itself excluded) — need another op covering [100,200]: only [100,200]. So minCover_excl = INF for that. Hmm, then consider using two ops as type-2: gap = intersection = empty → but wait if disjoint, then union of two type-2 ops = [1,N]? Let's check: op [100,200] as type2 covers [1,99]∪[201,1000]. op [201,300] as type2 covers [1,200]∪[301,1000]. Union = [1,1000]. Yes! So cost 2. Because disjoint intervals as type-2 cover everything.

So to make the answer large, we need intervals that pairwise intersect, and... hmm. Let's think: if all intervals pairwise intersect (Helly in 1D → common intersection point), then... Suppose all intervals contain point c. Then: type-1 ops cover subsets containing c; type-2 ops cover [1,N]\[L,R] where L ≤ c ≤ R, so they miss [L,R] ∋ c. The union of type-2 ops covers [1, maxL - 1] ∪ [minR + 1, N], missing everything in [maxL, minR] ∋ c. And type-1 ops cover parts containing c. So c must be covered by a type-1 op: fine. But positions far from c: to cover position 1, need type-1 op with L=1 (then R ≥ c) or type-2 op with L≥2. Hmm, let's construct: N=1000, all intervals contain 500. E.g., intervals [490, 510] type things... To cover position 1 with type-1 we need an interval [1, r]. Suppose we have ops: [1,500],[501,1000]... those are disjoint → answer 2. Hmm.

So: intervals containing 500, and to cover 1 we need either an op with L=1 or two ops as type-2... Let's say ops: A=[1,1000]?? That's answer 1. 

Let's try to force answer 3 or more with all intervals containing a common point: ops: A=[1,600], B=[400,1000], C=[300,700], N=1000. Answer: type-1 A + type-1 B = [1,1000], cost 2! Hmm, because A covers [1,600], B covers [400,1000].

To force large answer we need the type-1 covering of [1,N] to require many ops, and type-2 usage to be inefficient. Type-2 usage: cost 1 + cover(gap). Gap = [L_i,R_i] for single op. So we want: for all i, cover([L_i,R_i]) expensive, and cover([1,N]) expensive.

E.g., N = 1000. Ops: intervals: [1,2],[2,3],[3,4],...,[999,1000] (999 ops, each length 2). Then type-1 covering [1,1000] needs ~500 ops. Type-2: any op [k,k+1] as type-2 covers [1,k-1]∪[k+2,1000], gap = [k,k+1], cover with type-1: op [k,k+1] itself but it's used → use [k-1,k] and [k+1,k+2]: cost 1+2 = 3. Hmm, or better: op [1,2] as type-2 covers [3,1000], then cover [1,2] with type-1 op [1,2]: cost 2. So answer 2.

Try: ops all of the form [a,b] with a≥2 and b≤N-1, so no op has L=1 or R=N, making type-1-only impossible; then type-2 must be used: with 1 op as type-2, gap = [L_i,R_i], and we need type-1 ops covering gap. If the ops are "nested" (all contain a common point), we could... Let's see: N=1000, ops: [2,999] ×1, plus [500,501]... Let's just think: is the answer always ≤ 3 when achievable? Let's try: cover requirement: we need at least ... hmm.

Think about it: to cover position 1 and position N:
- Case (a): exists op with L=1 and exists op with R=N → type-1 those two → cost 2. (Unless same op [1,N] → cost 1.)
- Case (b): op with L=1 doesn't exist but op with L≥2 exists → type-2 it covers [1,L-1] ∋ 1. Then position N: need op with R=N (type-1) or op with R ≤ N-1 (type-2). 
  - If exists op with R = N: hmm, then type-2 of an op with L ≥ 2 covers 1, type-1 of op with R=N covers [L',N]. Do these cover everything? Not necessarily.
  
Hmm. Let's think about the minimum answer being potentially large: I'll try to construct. Let's take N = 10^6 and think of ops that are all "long" intervals containing the middle, e.g., [10^5, 9*10^5]. Then type-2 covers [1, 10^5 -1] ∪ [9*10^5+1, N], gap = [10^5, 9*10^5] which requires type-1 covering: with one op [10^5,9*10^5] used as type-2, we need to cover the gap with other ops. If we have M-1 other ops equal to the same interval, then 1 op suffices → total 2. If we have only ops that are subsets... Suppose ops: A = [10^5, 9*10^5], and B = [10^5, 5*10^5], C = [5*10^5+1, 9*10^5]. Then A as type2 covers ends, gap = [10^5, 9*10^5] covered by B and C: cost 3. Alternatively: C as type2 covers [1,5*10^5] ∪ [9*10^5+1, N], then need [5*10^5+1, 9*10^5] covered by type-1: A or C(excluded)... A works: cost 2. Hmm.

Try to make it hard: all ops contain the center point 500, and no op reaches near the ends, and intervals are such that any 2 intervals' union misses something... e.g., N=1000, ops: [400,600], [300,700], [200,800], [100,900]. Any type-2 of [400,600]: covers [1,399]∪[601,1000]; gap [400,600]: needs op [400,600] (excluded) → use nothing else covers... [300,700] covers [400,600]! yes → cost 2. Hmm.

Since all ops contain the center, any op covers the center; and for the ends, using one op as type-2 covers both ends [1,L-1] and [R+1,N]. The gap is [L,R]. Any other op covers part of the gap. To cover the gap with minimal ops: the gap is [L_i,R_i] for the chosen type-2 op i. If ops are nested intervals containing center: the widest op covers the narrowest gap. So if we choose the narrowest op as type-2, the widest op covers the gap → cost 2 (if there are ≥2 distinct ops). So nested is easy.

To make it hard: ops with equal-ish widths but different positions, all containing the center? Not possible if same width and both contain center — they'd be identical. Hmm.

What if ops don't share a common point but pairwise intersect (impossible in 1D). So intervals either share a common point or there are two disjoint ones (then answer ≤2 as shown). So:

If there exist two disjoint intervals → answer ≤ 2.
Else all intervals share a common point c (Helly). Then answer = ? With common point c, we need to cover [1,c-1] and [c+1,N]. Using type-2 ops: op i covers [1,L_i-1] and [R_i+1,N]. The best is the op with max L_i (call it P) and the op with min R_i (call it Q). Note L_i ≤ c ≤ R_i for all i, so max L = L_P ≤ c and min R = R_Q ≥ c. Gap = [L_P, R_Q] ∋ c... 

Hmm, so with all intervals containing c, the gap after one type-2 op (op P, say) is [L_P, R_P]. Need to cover with type-1 ops. Hmm.

OK here's a cleaner way to think: In general the answer might be more than 2. Let's just think about how to compute it efficiently, perhaps with a different algorithmic approach.

Let me reconsider. Let's define the problem as: minimize number of ops such that union covers [1,N]. Let's think about a DP/greedy formulation over "the type-2 ops are used to handle the extremes".

Alternative formulation: think of the complement. We need every position covered. Position p is covered iff (∃ type-1 op with L ≤ p ≤ R) or (∃ type-2 op with L > p or R < p).

Let's define: for each p, define the set of ops. Hmm.

Let me think about a totally different approach: the answer K; think of choosing K ops. Given the structure, maybe a clever greedy: 

Think about the sorted list of ops. Hmm.

Let's look at this from the perspective of the intended solution for the original problem. Let me try to recall: I think this is AtCoder ARC 143 F? or "AGC 059"? Hmm. Let me think about the answer format: print K then op string. The intended solution probably: 

Observation: We should think of each op as covering a set. Note that operation 1 and operation 2 for op i partition [1,N] into [L_i,R_i] and the rest. So each op contributes exactly one of two complementary sets. So: total coverage = [1,N] iff for every p, there's an op i such that p ∈ (chosen set of i).

Equivalently: consider the "uncovered" set. Hmm. Let's think of it as: we want to choose for each op a side (interval or complement). Let S = set of chosen ops. Consider a position p not covered: means all ops in S have p in their non-chosen part, i.e., for each op i in S: if type 1, L_i ≤ p ≤ R_i; if type 2, p ∉ [L_i,R_i].

Hmm, I want a min-cost structure. Let's think of it as a 2-SAT-ish / covering problem where cost = |S|. Hmm.

Since the answer might be large but the structure is simple, let's think about the greedy in terms of the gap:

Let's define: for the chosen type-2 ops, gap = [maxL, minR]. Let's think of choosing the gap [a, b] (a ≤ b+1; if a > b, gap empty). Cost = minT + minCover([a,b]).

For a given gap [a,b], minT (min number of type-2 ops with maxL = a, minR = b... actually we just need coverage outside the gap fully covered): Let's define more loosely: gap [a,b] is valid if the type-2 ops used cover [1,a-1] ∪ [b+1,N] and the type-1 ops cover [a,b]. Type-2 op covers [1,L-1]∪[R+1,N] ⊇ ... For the union of type-2 ops to cover [1,a-1]∪[b+1,N]: it suffices that max L ≥ a and min R ≤ b... wait we need [1,a-1] covered: need max(L_i - 1) ≥ a - 1, i.e., max L ≥ a. And [b+1,N] covered: need min(R_i + 1) ≤ b+1, i.e., min R ≤ b. Then the uncovered region is [maxL, minR] ⊆ [a,b]. Fine (over-coverage is OK).

So: given a and b with the type-1 ops covering [a,b], we need type-2 ops with max L ≥ a and min R ≤ b. Minimum count: 1 if there's an op with L ≥ a and R ≤ b (i.e., an op whose interval is inside [a,b]!) — because then it covers [1,L-1] ∪ [R+1,N] ⊇ [1,a-1]∪[b+1,N]. Yes! 2 ops otherwise (if possible).

So: cost = 0 if [a,b] = [1,N] and no type-2 (i.e., type-1 cover [1,N]); 
= 1 + minCover_excl([L,R]) if type-2 op is a single op i (gap = [L_i,R_i]);
More generally: cost = min over choices.

So the answer = min over:
(i) minCover([1,N]) using type-1 only.
(ii) For each pair (a,b) such that there is an op with L≥a, R≤b, and [a,b] coverable by type-1 ops: cost = 1 + minCover([a,b], excluding that op).

Hmm, this is still complex but let's think about it as: for each op i used as type-2, the gap is [1,N] \ ([1,L_i-1]∪[R_i+1,N]) = [L_i, R_i]. So gap = [L_i,R_i] exactly (the region not covered by op i). Yes, so it's case (ii) with a = L_i, b = R_i. OK so consistent with before.

So we need: min over i of [1 + minCover_excl_i([L_i,R_i])] and min over pairs {i,j} of [2 + minCover_excl_{i,j}([max(L_i,L_j), min(R_i,R_j)])]... 

Hmm wait, but I realize with 2 type-2 ops i,j: gap = [maxL, minR] which is the intersection. And we need type-1 ops covering the intersection. So cost = 2 + minCover([maxL,minR]). And minCover could be computed with any other ops.

But here's a simplification: for 2 type-2 ops, cost = 2 + c where c = minCover(intersection). If c = 1, total 3. If c ≥ 2, total ≥ 4. Meanwhile: is total 3 achievable otherwise? Let's think about the minimal possible answer in general.

Let me hypothesize the intended solution structure and think about the actual answer bound. Hmm, let me try to search memory harder: "operation 2 sets x_j = 1 for j not in [L,R]" — this smells like AtCoder problem "ARC 158 F"? Hmm. Or maybe it's from "AGC"? Let me think about the constraints again: N ≤ 1e6, M ≤ 2e5. The output includes the op string of length M. So the algorithm is O(M log M) probably plus maybe O(N) or O(N/64).

I think the intended solution might be: the answer is min over a few candidate structures, and each candidate is computed greedily. Let me think about a cleaner characterization of the optimal solution.

Let's think about the optimal solution as follows. Let T be type-2 ops, and let a = max_{i∈T} L_i, b = min_{i∈T} R_i (with a=1,b=N if T empty... hmm, if T empty, gap=[1,N]). Then S1 covers [a,b]. 

Claim: in an optimal solution, |T| ≤ 2 (we can replace T with at most 2 ops achieving the same a and b? Careful: if |T| ≥ 3, take the op with max L (a) and the op with min R (b); dropping the rest keeps a and b the same, and coverage outside [a,b] is still complete? Dropping op k: coverage of remaining type-2 ops = [1,a-1] ∪ [min R remaining + 1, N]. Hmm, if op k had the min R, dropping it changes b. But we kept the op with min R. So dropping other ops: coverage becomes [1, a-1] ∪ [b+1, N] still (since op with max L gives prefix [1,L_max - 1] = [1,a-1], op with min R gives suffix [b+1,N]). Yes! So |T| ≤ 2 WLOG. Good.

So answer = min(
   c0 = minCover([1,N]),
   min_{i} [1 + cExcl_i([L_i,R_i])],
   min_{i<j, intersecting} [2 + cExcl_{ij}([maxL, minR])]
)

Now, for the third term: gap = intersection which is contained in both [L_i,R_i] and [L_j,R_j]. Hmm.

Let's think about whether the third term can beat the others. Let's consider: if all intervals contain a common point c. Then... Hmm, let's think about whether the answer is bounded by 3 or something.

Let's think about lower bounds on the answer in the "all intervals contain c" case. Positions 1..c-1 and c+1..N need coverage. Hmm.

Let's think about the specific structure: type-1 ops cover intervals containing c (since all intervals contain c). The type-2 op i covers [1,L_i-1]∪[R_i+1,N] where L_i ≤ c ≤ R_i.

Suppose the answer is K. Positions to the left of c: 1..c-1. Covered by: type-1 ops with R... any type-1 op covers [L,R] ∋ c so covers left part if L < p. Type-2 ops cover left part if L_i > p.

Hmm, let me try to construct a case with large answer:
N = 100. Ops: all intervals containing 50: e.g., [1,50]? no that reaches position 1. Let's use intervals [25,75], [30,70], [35,65], ..., nested. Then type-2 of the narrowest [x,y] leaves gap [x,y] covered by the widest → cost 2.

Non-nested all containing 50: [40,60], [45,70], [50,55], ... Type-2 of [50,55]: gap [50,55], covered by others (e.g., [40,60] covers [50,55]) → cost 2.

To avoid cost 2, we need: for every op i, the gap [L_i,R_i] cannot be covered by a single other op (excluding i). I.e., no other op contains [L_i,R_i] (as a superset). Also no two disjoint ops. Also type-1 cover [1,N] must be expensive.

If no op contains another op's interval, then intervals are in "general position" (no nesting). Sorted by L increasing, R must be decreasing for pairwise intersecting (else disjoint). E.g., [1,10],[2,9],[3,8],... but L=1 means type-1 op covers position 1... Let's avoid L=1 and R=N: intervals [2,10],[3,9],[4,8],[5,7] with N=20? Check pairwise intersecting: yes all contain 5-6ish. Any op containing another? [2,10] contains [3,9]! Yes nesting. Hmm. To avoid nesting with decreasing R: need strictly... if L_i < L_j then R_i > R_j → i contains j. So nesting is forced if intervals pairwise intersect and sorted by L. So for pairwise intersecting intervals with no nesting, we need equal L's: e.g., [3,10],[3,8],[3,6] — same L, decreasing R: [3,10] contains [3,8]. Nesting again. So: pairwise intersecting intervals always have a containing relation? Given two intervals [a,b], [c,d] intersecting: if a ≤ c then... they intersect means max(a,c) ≤ min(b,d). If a ≤ c: intersect means c ≤ d and c ≤ b, so [c,d] ⊆ ... we need b ≥ c and d ≥ c: so [c,d] and [a,b]: c ≥ a, d vs b unknown. If d ≤ b then [c,d] ⊆ [a,b]. If d > b, then [a,d] ⊇ both but not nesting between them. Example: [1,5], [3,7]: neither contains the other, they intersect. And sorted by L: L: 1 < 3, R: 5 < 7 increasing. So we can have chains: [1,5],[3,7],[5,9],[7,11],... a "staircase". These pairwise intersect if consecutive ones overlap enough: [1,5],[3,7] overlap; [1,5],[5,9] touch at 5; [1,5],[7,11] disjoint. So staircase with overlapping window.

So consider ops forming a staircase: [i, i+k] for i=1..m with N large, k moderate. Pairwise intersect if |i-j| ≤ k. All contain... common intersection = [max L, min R] = [m, 1+k] nonempty iff m ≤ k+1. Otherwise pairwise intersecting but no common point, and there exist disjoint pairs → answer 2.

So if there's no disjoint pair, all intervals share a common point (Helly for intervals). Right: for intervals, pairwise intersecting ⟺ common intersection nonempty. And in that case, sorted by L, R must be... hmm, with common point c: intervals with L ≤ c ≤ R. Sorted by L increasing, R need not be monotonic: e.g., [1,100],[2,3],[4,100]? Common point: c must be ≤ 3 and ≥ 4 → no. Hmm: with common point c: L_i ≤ c ≤ R_i for all i. Sort by L increasing: L_1 ≤ L_2 ≤ ... Does i<j imply R_i ≥ R_j? No: [1,50],[2,100],[3,4]: common point must be in [3,4]. Fine, so R not monotonic. But nesting: [1,50] and [2,100] don't nest. OK.

So general structure: all intervals contain c. Then answer = ? We need to cover [1,c-1] and [c+1,N] plus c.

Let's think about which ops as type-2: op i covers [1,L_i-1]∪[R_i+1,N]. The best single op for covering ends: max L_i (best prefix). Hmm.

OK, let's step back and think about a general efficient algorithm rather than case analysis.

General problem: min |S| such that we can assign types making union = [1,N]. Equivalently:

Answer = min over (a, b) [gap endpoints] of (minT2(a,b) + minCover1(a,b)) where minT2(a,b) = min number of ops needed as type-2 to have maxL ≥ a and minR ≤ b... wait we need coverage of [1,a-1]∪[b+1,N] which as computed requires maxL ≥ a and minR ≤ b — hmm, but actually more precisely we need [1,a-1] ∪ [b+1,N] ⊆ coverage. Coverage = [1, maxL-1] ∪ [minR+1, N]. Need a-1 ≤ maxL-1 and b+1 ≤ minR+1 → maxL ≥ a, minR ≤ b. Right.

And minT2(a,b): 1 if ∃ op with L ≥ a and R ≤ b (then that op alone: maxL ≥ a? careful, using single op i: maxL = L_i ≥ a and minR = R_i ≤ b ✓). Else 2 if ∃ ops i,j with... we need maxL ≥ a from one op and minR ≤ b from another (or same): so ∃ i with L_i ≥ a and ∃ j with R_j ≤ b. If i and j exist (possibly equal), minT2 = 2 (unless i=j case which is 1). Also need to handle the exclusion from minCover1 — ops used as type-2 can't be used as type-1. Complication again, but let's see: if minT2 = 2 with ops i (L_i ≥ a) and j (R_j ≤ b), and the type-1 cover of [a,b] needs ops... could conflict only if the cover uses i or j. Hmm.

Let's simplify: I'll consider the answer as min over a manageable set of candidate computations, each computed greedily, and accept slight suboptimality? No, need exactness.

Hmm, let's think about the problem from the perspective of: what does the optimal solution look like in terms of the gap? The gap [a,b] where a = maxL over T, b = minR over T. Note that a and b come from ops. So candidates: (a,b) = (L_i, R_i) for |T|=1, or (max(L_i,L_j), min(R_i,R_j)) for |T|=2.

Alternatively, think of it as: the gap [a,b] with a ≤ b; cost = 1 + cExcl if ∃ op with L=a, R=b (using it as the single type-2)... 

Let me simplify by noting: cost with T of size 1 = 1 + cExcl_i([L_i,R_i]) ≥ 1 + ... and cost with T size 2 = 2 + cExcl_{ij}(intersection).

Note that the intersection [maxL, minR] ⊆ [L_i,R_i]. So if we can cover [L_i,R_i] with k ops (excluding i, and possibly also using j?), then... Hmm.

Let's consider: is it ever the case that the optimal is the T=2 case? Suppose optimal T = {i,j} with gap G = intersection, and type-1 set S1 covering G, cost 2 + |S1|. Consider instead T = {i} (or {j}) with gap [L_i,R_i] ⊇ G. Then we need to cover [L_i,R_i] with type-1 ops. We have S1 covering G. [L_i,R_i] \ G consists of up to 2 parts: [L_i, maxL-1] and [minR+1, R_i]. If we could cover those with 1 more op... total cost = 1 + |S1| + 1 = |S1| + 2 = same. So it's a tie, not better. If those parts can't be covered by 1 op, T={i} is worse.

So the T=2 case can be strictly better than T=1 case. Example: ops i=[1,100], j=[50,200]... N=200: gap = [50,100]. Type-1 ops available: hmm.

Let's construct a concrete example where T=2 is strictly optimal, to gauge whether we need to handle it. Ops: i = [1, 10], j = [5, 20], and ops needed to cover gap [5,10]: [5,7],[8,10] (2 ops). N=100.
- T=1 with i: gap [1,10]: cover with type-1: [1,10] not directly available (i is used as type-2); [5,7]∪[8,10] covers [5,10] but not [1,4]. Need op covering [1,4]: none. j is excluded (used as type 2). So infeasible with T={i}.
- T=1 with j: gap [5,20]: cover: [5,7],[8,10] covers [5,10]; need [11,20]: none. Infeasible.
- T=2 with i,j: gap [5,10] covered by [5,7],[8,10]: cost 4.
- T=0: cover [1,100]: need L=1: only i. Then need to reach 100: R max is 20 → infeasible.
So answer 4 with T=2. So yes, T=2 matters. Hmm, and in general T=2 matters. So we need a robust algorithm.

OK so let's design an algorithm that handles general T (size ≤ 2) efficiently.

Let me restate: we want min over:
- A = minCover([1,N]) using all ops as type-1.
- B = min over i of [1 + minCover([L_i,R_i]) using all ops except i].
- C = min over pairs (i,j) of [2 + minCover([max(L_i,L_j), min(R_i,R_j)]) using all ops except i,j].

For C: the gap is the intersection. Note that if we pick i,j to maximize... Let's think about which pairs are good: we want the intersection to be easy to cover. Since the gap ⊆ both intervals, and we want minimal 2 + minCover(gap). 

Hmm, here's an idea: For C, note that the gap [maxL, minR] is contained in [L_i,R_i], so minCover(gap) ≤ minCover([L_i,R_i])... but exclusion issues. Let's think about a different decomposition:

Alternative approach: Let's think about the problem as covering with the following greedy: We need to cover [1,N]. Let's think of "the last type-1 op covers a suffix" etc.

Hmm, maybe think of it as a shortest path problem: states = "currently covered prefix [1, p]"? But type-2 ops cover prefixes and suffixes...

Let's think about the structure: final coverage = [1,N]. Let's denote by X = union of type-1 intervals (a union of intervals, but for covering purposes, think of it as covering the gap region), and Y = union of type-2 ops' complements = [1,maxL-1] ∪ [minR+1,N].

The gap G = [maxL, minR] must be covered by X. Since X is a union of intervals, and it covers G. But the parts of X outside G are "wasted" — but they might be needed? No: if X covers [1,N] \ Y, and X's coverage outside G is not needed (since Y covers outside G). But X's coverage might be needed for positions covered by nothing... only G is uncovered by Y. So effectively X need only cover G. But careful about which ops are used for Y: only 2 (maxL and minR ops). So the type-1 ops are chosen freely to cover G.

So the problem reduces to: choose a "gap" [a,b] (possibly [1,N] when T=∅), and cost = minT(a,b) + minCover1([a,b]) where the ops used for T are excluded.

Now let's think about minT(a,b) and exclusion jointly: we need type-2 ops with maxL ≥ a and minR ≤ b, i.e., ∃ op with L ≥ a (call set P) and ∃ op with R ≤ b (set Q). Minimum |T| = 1 if ∃ op with both L ≥ a and R ≤ b, else 2 (if P and Q nonempty; note if the op with L≥a and op with R≤b are the same op, then it's 1).

Hmm, but here's the thing: given the gap [a,b], if we use op i as type-2 with L_i ≥ a and R_i ≤ b, then the gap is really [L_i, R_i] ⊆ [a,b], and we over-specified. So better to consider the actual gap.

Let's reformulate the search: the answer = min over all valid configurations. Let's think of it as: choose the type-1 covering set S1 and the type-2 set T. The cost = |S1| + |T|.

Alternative viewpoint: think of it as a two-phase problem. Phase 1: type-2 ops define gap [a,b]. Phase 2: type-1 ops cover [a,b] minimally.

To search efficiently: Let's consider all possible gaps [a,b] where a is some L_i and b is some R_j (or a=1,b=N). Number of candidates O(M^2) — too many. Need smarter.

Let's think about the structure of the optimal min-cover for [a,b]: greedy from left: cur = a, repeatedly pick interval with L ≤ cur and max R. Hmm.

Alternative idea: think about the problem in reverse: Let's define the function f(a, b) = min # ops (excluding T) to cover [a,b]. Hard.

New approach: think about the answer as a small number plus something? Let's think about the "minCover" computations: minCover([a,b]) where the intervals are all M. Hmm.

Let me think about the problem differently — as a graph/DP where we decide the types.

Insight: Let's think about which positions are "hard to cover". Actually, let's think about the problem as: we need to cover positions 1 and N specifically, and everything in between. Let's think about the following parametrization: Let's say the type-2 ops used are determined by a = maxL and b = minR. Then gap = [a,b]. For the gap we need type-1 cover. 

Since cost = |T| + |S1| and |T| ∈ {1,2}, and given the structure, maybe we can bound: the answer is min(A, B, C) where:

For C, we need min over pairs. Note that for the pair (i,j), gap = intersection = [max(L_i,L_j), min(R_i,R_j)]. Let's sort intervals by L. For a fixed i (as the one with maxL), we want j with min R_j small but ≥ max(L_i, L_j)... hmm, the gap is [max(L_i,L_j), min(R_i,R_j)].

Hmm, let's think about which pairs are worth considering: For the gap to be small (or empty), we want L_j large (if L_j > L_i then a = L_j) and R_i small. Hmm.

Alternatively: let's think about C differently. Cost 2 + minCover(gap). If minCover(gap) = 0 impossible (gap nonempty). If gap is a single point or small, minCover might be 1.

Honestly, maybe there's a neat way: think of the problem as a shortest path in a DAG over positions, where nodes are "critical points" (L values and R values) and edges correspond to operations. Let me think.

Total cost K. Let's think about the sequence of operations in terms of covering. Hmm, let me think about the problem as: we must cover [1,N]. Let's think about the "leftmost uncovered" greedy:

Standard min-cover of [1,N] with intervals: sort by L, greedily extend. That gives A.

Now with type-2 ops allowed... Let's think about the following: we choose at most 2 type-2 ops. Let's enumerate candidates smartly:

For the type-2 set T, the relevant quantities are a = maxL, b = minR, and the gap [a,b]. Note:
- The prefix coverage [1,a-1] and suffix [b+1,N].
- The gap [a,b].

Claim: In an optimal solution with T = {i,j} (|T|=2), we can assume i and j are "extremal" in some sense. Hmm.

Alternatively, let's think about the problem as follows: the answer = min over a of [ cost_to_cover_left_and_gap ]. Hmm.

Let me think about a cleaner formulation of the whole thing:

We need to cover [1,N]. Consider the "critical" positions: the ops' L and R values plus 1 and N+1. Between critical points, coverage is constant... hmm, not exactly: type-2 ops cover prefix and suffix, so coverage pattern changes at L and R+1.

Let's think of the coverage as determined by: maxL (call it a) and minR (call it b) from type-2 ops, plus the union of type-1 intervals. So the whole problem = choose a and b (from ops) and a set of type-1 intervals covering [a,b] (if a ≤ b), and the type-2 ops must satisfy maxL ≥ a, minR ≤ b (we can just set a = maxL, b = minR exactly).

Let's define: for the answer, iterate over the "gap start" a ∈ {L_i} ∪ {1}, and for each a find the best b. Hmm, and cost = |T| + minCover([a,b]).

Alternatively iterate over b ∈ {R_i} ∪ {N}: for each b, best a.

Hmm. Since minCover([a,b]) is itself a greedy computation... Let's think about the min-cover greedy: to cover [a,b], start at a, pick the interval with L ≤ a... this greedy: we want to cover [a,b] with fewest intervals. The greedy: cur = a; while cur ≤ b: choose among intervals with L ≤ cur the one with max R; if that R ≤ cur - 1 → infeasible (can't cover point cur); set cur = R+1. 

Actually careful: intervals with L ≤ cur and R ≥ cur needed to cover point cur. We want to cover [cur, b]. Choose the interval with L ≤ cur maximizing R; that's optimal (standard exchange argument).

Now the type-2 ops also reduce [a,b]... hmm, wait, actually there's an important subtlety: type-2 ops' coverage [1,a-1]∪[b+1,N] means we don't need type-1 to cover the outside. So the gap is exactly the region needing type-1 coverage.

Hmm, let me think about the total complexity if we do: for each candidate a (O(M) choices) compute something in O(log) ... but the min-cover greedy from a depends on b too.

Let me think about a cleverer approach: think of the problem as a shortest path / DP where we process the array left to right and decide coverage. Hmm.

Alternative: think about the problem in terms of "how many ops of each type" and use the following: 

Let's define the answer via: min over (i, j) pairs... Let's think about the final structure: The type-1 ops covering the gap [a,b] form a chain. Total ops = |T| + chain length.

Maybe simpler: let's just consider the answer being at most 2 + (something small)? No...

Let me try yet another angle: Let's think about the problem as covering [1,N] where we have "big" moves (type-2) that cover the outside. Let's define the following greedy/DP over positions: 

Define state = (current leftmost uncovered position p, and whether we've used type-2 ops). Hmm, but type-2 ops are "global".

Hmm, think about it as: The final answer's structure: Let T be type-2 ops with maxL = a, minR = b. Gap = [a,b]. The type-1 ops cover [a,b]. So we need: a chain of intervals covering [a,b], and intervals i,j with L_i = a? No, L_i ≤ a with equality for the max... Actually T's max L = a and min R = b, so a = maxL over T and b = minR over T; the ops in T have L ≤ a and R ≥ b, with at least one achieving each.

To find the min cost, we can iterate over the pair (a, b) but that's O(M^2). Let's find structure:

Since cost = |T| + minCover([a,b]) and |T| ≥ 1, and minCover is monotone-ish...

Alternative approach: think about it as follows. Let's consider all possible "gap" intervals [a,b] where a ∈ {1} ∪ {L_i} and b ∈ {N} ∪ {R_i}. Actually a = maxL over T means a = L_i for some i ∈ T, unless T = ∅. So a ∈ {L_i} ∪ {1}. Similarly b ∈ {R_i} ∪ {N}.

Hmm, O(M^2) pairs. But maybe we can restrict: for the optimal solution, is the gap either [1,N] or exactly [L_i,R_i] for some i (T size 1) or an intersection? We showed intersections matter.

Hmm, let's think about the intersection case more: T = {i,j}, gap = [max(L_i,L_j), min(R_i,R_j)]. WLOG L_i ≥ L_j, so a = L_i. Then j has R_j (b = min(R_i,R_j)); if R_j ≤ R_i, then b = R_j and gap = [L_i, R_j]. So the gap = [L_i, R_j] where L_i ≥ L_j and R_j ≤ R_i, i.e., i has larger L and j has smaller R. So we're choosing an op with large L and an op with small R, gap = [L_i, R_j] (needs L_i ≤ R_j to be a valid nonempty gap... if L_i > R_j the intervals are disjoint and the gap is empty → cost 2).

So for T = {i,j} with i ≠ j: gap = [L_i, R_j] where L_i ≥ L_j, R_j ≤ R_i. So essentially, we want to choose a and b to minimize |T| + minCover([a,b]) where |T| = 2 requires ops with L ≥ a and R ≤ b. And here a = L_i, b = R_j.

Hmm OK. Let's think about the following algorithm: For each candidate gap [a,b] we need minCover([a,b]) with the ops excluded. Let's simplify the exclusion issue: I claim we can relax exclusions and the answer would still be correct? Let's check: if we compute cost = 2 + minCover([a,b]) using all ops including i and j (which are used as type-2), could we get an underestimate? Suppose minCover([a,b]) uses op i itself. Op i = [L_i, R_i] ⊇ [a,b]... e.g., a = L_i, b = R_j ≤ R_i, and minCover uses op i to cover [a,b] (since L_i = a ≤ b and R_i ≥ b). Then cost = 2 + 1 = 3 but actually op i is used as type-2, so we'd need another op → cost 4. So relaxation could underestimate. But note: in that case, the "gap" [a,b] could be replaced by the gap [L_i, R_i] with T = {i} alone: cost 1 + minCover_excl_i([L_i,R_i])... hmm which might be 1 + something. Hmm, let's think: is there always an alternative that achieves the same or better cost without exclusion issues?

Let's think: Suppose optimal solution has T = {i,j}, gap [a,b] = [max L, min R], type-1 set S1 covering [a,b]. Cost = 2 + |S1|.

Consider the alternative: T' = {i} where L_i = a is the max-L op. Gap' = [L_i, R_i]. Then we need type-1 ops covering [L_i, R_i]. S1 covers [a,b] = [L_i, minR]. Plus we need to cover [minR+1, R_i]. Hmm, could use op j? j = [L_j, R_j] with R_j = minR, so j doesn't cover beyond minR. Hmm. Other ops with R > minR... not guaranteed. So this alternative might be infeasible.

OK so exclusions matter. Let's think about how to handle this properly but efficiently.

Alternative plan: Let's do the following clean approach:

Step 1: Compute A = minCover([1,N]) with all ops.
Step 2: For each op i, compute B_i = 1 + minCover([L_i,R_i]) excluding op i. Take B = min B_i.
Step 3: Compute C = min over pairs of 2 + minCover(intersection) excluding both.

For step 3, note that intersection = [max(L_i,L_j), min(R_i,R_j)] ⊆ [L_i,R_i] ∩ [L_j,R_j]. Hmm. Since we exclude i and j, and the gap is inside both, maybe we can handle it as: for each pair (i,j), the gap ⊆ [L_i,R_i]; minCover excluding i,j... 

Alternatively, reformulate step 3 to avoid pairs: 

Think of the final answer as: cost = |S1| + |T|. Let's think about a "2-phase" greedy:

Hmm, let me think about the problem in terms of the following DP:

We must cover [1,N]. Let's think about the union of type-1 ops as covering [a,b] (they may cover more, but WLOG we can think of them as covering exactly a region [a', b'] which might be disjoint from the gap? No—if type-1 ops don't cover part of the gap it's infeasible).

Hmm, let's think about it as: the answer = min over (a,b) of [needT2(a,b) + minCover1_excl(a,b)].

Simplification attempt: Let's define the problem as covering [1,N] where we choose a set S of ops with types. Let's think about the following two cases:

Case I: no type-2 ops (T=∅): A.
Case II: at least one type-2 op. Then position 1 is covered by some type-2 op with L ≥ 2, or by a type-1 op with L=1. Similarly for N.

Hmm, let's think about the structure: we need to cover [1,N]. Let's think of the leftmost part [1, a-1] and rightmost [b+1, N] covered by type-2 ops, and [a,b] by type-1 ops. 

Let's consider a DP from left to right? Define the state as "we have covered [1, p]". Hmm, but type-2 ops give non-contiguous coverage.

Alternatively: Let's think about the answer as min over i of [something] where i is the op with max L, and j is the op with min R. Note there are M choices for each, so M^2 pairs = 4e10 — too many. But maybe the structure limits it: for T = {i,j} with a = L_i and b = R_j, we need the gap [a,b] covered by type-1 ops excluding i,j. Since gap ⊆ [L_i,R_i] and gap ⊆ [L_j,R_j], hmm.

Key insight attempt: For T = {i,j} with gap G = [a,b] = [L_i, R_j] (L_i ≥ L_j, R_j ≤ R_i), consider the alternative solution: use ops {i,j} as type-2 but... hmm, what if instead we use a different pair?

Let me think about the "minCover" of G. The greedy for covering [a,b]: it uses intervals with L ≤ current position. Since all ops have L ≤ ... hmm.

Let me think about the total cost differently: total cost = |T| + |S1|. In case T={i,j}: |T|=2. So we're looking for a solution with cost 2 + |S1| where S1 covers the intersection of two ops' intervals. Alternatively, cost 1 + |S1'| where S1' covers [L_i,R_i] for single op i (excluding i).

Hmm, here's a thought: For T = {i,j} and S1 covering G = [L_i, R_j] (with L_i ≥ L_j, R_j ≤ R_i): the ops in S1 have L values ≤ ... they can be anything but must cover G. Now consider: can we instead use T = {j'} and S1' = S1 ∪ {something}? Hmm.

Alternatively: consider T = {i} with gap [L_i, R_i] ⊇ G. We need to cover [L_i, R_i]. We have S1 covering G = [L_i, R_j]. We need additional ops covering [R_j+1, R_i]. Hmm, if no op covers that, infeasible.

OK, let me think about the problem from the answer's perspective: maybe the intended solution is based on the observation that the answer is at most 2 when... no.

Hmm, let me reconsider. Let me look at the problem constraints: M ≤ 2e5, N ≤ 1e6. Output all M ops. So the algorithm probably does something like O(M log M). Let me think about a solution with the following structure:

The answer = min(A, B, C) where:
A = minCover([1,N]) — standard greedy, O(M log M).
B = min over i of (1 + minCover_excl_i([L_i,R_i])).
C = min over pairs of (2 + minCover_excl_{ij}(intersection)).

Let's think about computing B efficiently: For each i, minCover([L_i,R_i]) excluding i. Hmm, O(M) queries each potentially O(M) steps.

Idea: Note that minCover([L_i,R_i]) is either 1 (if some op j≠i dominates [L_i,R_i]: L_j ≤ L_i, R_j ≥ R_i) or ≥ 2. And B ≥ 2 always in that case. Hmm.

But maybe the answer can be large (e.g., the earlier example with A large). Let's re-examine: if the answer is large, then B and C are large too presumably. Hmm, but computing exact min requires care.

Let's think about the greedy min-cover more carefully to see if there's a way to compute "min cover of [a,b]" for many (a,b) efficiently.

Alternative approach — think about the problem as a shortest path in a DAG:

Nodes: positions? Let's think about the structure of the optimal solution again: T = {i,j} (or fewer), gap G, and S1 covers G via a chain. Let's think about the chain: it's a sequence of intervals covering [a,b] contiguously: interval 1 with L ≤ a and R = r1 ≥ b? Or the chain: pick interval with L ≤ a, max R → covers to R1; then next with L ≤ R1+1, etc. So the chain is determined by a "path" in the DAG of intervals.

Let's define the DAG: nodes = "leftmost uncovered position" values, which are of the form R_k + 1 for some op k, or the initial a. Hmm, but a is variable.

Maybe a cleaner approach: think about the problem as: we need to cover [1,N]. Let's define the greedy from both ends? Hmm.

Let's try to think about the problem from scratch with the goal of a clean algorithm.

Since the coverage from type-2 ops is [1,a-1]∪[b+1,N] with a = maxL, b = minR, and the rest is covered by type-1 ops, let's think about the following: 

For the type-1 ops to cover [a,b], and the type-2 ops to have maxL = a and minR = b.

Let's sort ops. Let's think about what a and b can be: a = L_i for the op i used as type-2 with max L; b = R_j.

Now here's a simplification: For a fixed a (from op i) and b (from op j), the cost = |T| + minCover([a,b]) with T of size 1 or 2. Note that |T|=1 requires i=j (the same op provides max L and min R), i.e., a = L_i, b = R_i. |T| = 2 for any pair. So:

Answer = min over:
- [1,N] fully covered by type-1: cost A.
- For each i: 1 + minCover_excl_i([L_i,R_i]).
- For each pair (i,j) [i may equal j? no]: 2 + minCover_excl_{i,j}([max(L_i,L_j), min(R_i,R_j)]).

Hmm, let's think about whether we can restrict the pairs in the third case. The gap G = [max(L_i,L_j), min(R_i,R_j)]. For the third case to be optimal with cost 2 + c where c = minCover(G): if c ≥ 2, cost ≥ 4. Meanwhile the second case might give ≤ 3 sometimes. Hmm.

I think we need a fundamentally better approach. Let me think about the problem as an optimization with a clever DP.

Reformulation: We want to cover [1,N]. Let's think about the "coverage constraint" per position p: 
∃ op i ∈ S with: (type 1: L_i ≤ p ≤ R_i) or (type 2: p < L_i or p > R_i).

Define for each op i and position p the two "indicator" functions. We want min |S|.

Hmm, think of it as: each op gives us a choice of two complementary sets. Equivalently: op i "covers p" if we choose type 1 and p ∈ [L_i,R_i], or type 2 and p ∉ [L_i,R_i]. So op i covers p iff (p ∈ [L_i,R_i]) XOR (we choose type 2)? Let's define t_i ∈ {0,1}: 0 = type 1, 1 = type 2. Op i covers p iff (1[p ∈ [L_i,R_i]] == 1 - t_i)... i.e., if t_i = 0 (type1), covers p iff p ∈ [L_i,R_i]; if t_i = 1 (type 2), covers iff p ∉ [L_i,R_i]. So op i covers p iff (p ∈ [L_i,R_i]) ≠ t_i... let's verify: t_i=0 → covers iff p ∈ interval → indicator = 1 = (1 ≠ 0) ✓. t_i=1 → covers iff p ∉ interval → indicator = 1 - 1[p∈] and (1≠1)=0... hmm: (1[p∈] ≠ t_i) = (1 ≠ 1) = 0, but we want 1 when p ∉. Let me redo: p ∉ → 1[p∈]=0, t_i=1 → 0 ≠ 1 → true → covers ✓. p ∈ → 1, t=1 → equal → false → doesn't cover ✓. t=0: p∈ → 1≠0 true → covers ✓; p∉ → 0≠0 false → doesn't ✓. So op i covers p iff (1[p∈[L_i,R_i]]) XOR t_i... no: XOR gives 1 when they differ. We want covers = (1[p∈] XOR t_i)? For t=0: covers = 1[p∈] ✓ (XOR with 0). For t=1: covers = NOT 1[p∈] ✓ (XOR with 1). Yes! covers iff (1[p ∈ [L_i,R_i]]) XOR t_i = 1.

So we need: for every p, ∃ i ∈ S with (1[p∈I_i]) XOR t_i = 1. Minimize |S| (with t_i free for i ∈ S).

Equivalently: for each p, the set of ops in S must include at least one op with "parity" matching. Hmm.

Let's define for each op i the function f_i(p) = 1[p ∈ I_i]. Then op i covers p if t_i = 1 - f_i(p).

So the condition: ∀p ∃ i∈S: t_i = 1 - f_i(p).

Since t_i is chosen per op (and ops not in S have no t), the problem: choose S and t to satisfy ∀p.

For a given p, the ops in S that can cover p: those with f_i(p) ≠ t_i. So if for some p, all ops in S have t_i = f_i(p)... then p is uncovered.

Equivalently: define for each p the "bad" condition: for all i ∈ S: t_i = f_i(p). 

Hmm, this is like a constraint satisfaction. Let's think about the structure: Let's sort positions. For p, f_i(p) as a function of p is the indicator of interval I_i.

Think of it as: the ops partition [1,N] into "regions" by their L and R values. Within a region between consecutive critical points, the vector (f_i(p))_i is constant. So there are O(M) regions. For each region r with vector v^r, the constraint is: ∃ i ∈ S with t_i ≠ v^r_i.

So: choose S ⊆ [M], t: S → {0,1}, such that for each region r: ∃ i∈S: t_i ≠ v^r_i. Minimize |S|.

Equivalently: NOT (∀ regions r: ∀ i ∈ S: t_i = v^r_i). The failure means: all ops in S have t_i equal to v^r_i for every region r, meaning all v^r_i are equal across regions (i.e., f_i is constant in p over all regions — which means f_i is constant over [1,N], impossible unless... f_i(p) = 1 for all p means I_i = [1,N]; f_i(p)=0 for all p means I_i empty, impossible since L ≤ R). Hmm wait, the condition "∀ i∈S: t_i = v^r_i for all r" means for each i ∈ S, f_i is constant across all regions = constant over all positions. Since f_i is the indicator of a nonempty interval [L_i,R_i] with L_i ≥ 1, R_i ≤ N: f_i is constant over all positions only if... f_i(p)=1 ∀p ⟺ I_i=[1,N]; f_i=0 ∀p ⟺ impossible. Hmm, but the constraint is per region: for region r, the constraint fails if ∀ i∈S: t_i = v^r_i. So it's about each region individually. Right, so:

For region r: uncovered iff ∀ i ∈ S: t_i = v^r_i. Since S is fixed and t fixed, this is a single condition per region. So feasible iff no region r has all ops in S agreeing with t.

Hmm, so let's think: define for each region r the vector v^r ∈ {0,1}^M. Condition: ∃ i ∈ S with t_i ≠ v^r_i, i.e., S ⊄ {i : t_i = v^r_i} = the set where t agrees with v^r. So: S ⊄ A_r(t) where A_r(t) = {i : t_i = v^r_i}.

Hmm. This is a complex combinatorial condition. Let's go back to the gap formulation which I think is cleaner and try to make it efficient.

Gap formulation: answer = min over a ∈ {1} ∪ {L_i}, b ∈ {N} ∪ {R_i}, a ≤ b+1, of [w(a,b) + minCover([a,b] restricted to ops not in T)].

Let's ignore the exclusion issue temporarily and see if we can find an efficient algorithm; then handle exclusions.

Actually — wait. Let's reconsider the exclusion issue. Claim: if we ignore exclusions (i.e., allow an op to be used both as type 2 and type 1 in the accounting), the computed cost might be too small. But let's check whether the optimum found ignoring exclusions can always be realized. Suppose the optimum computed (ignoring exclusions) is cost k with T = {i,j} and S1 covering G with S1 ∩ {i,j} ≠ ∅. Hmm, say i ∈ S1 (used as type 1 to cover part of G). Then actually we could just use i as type 1 and... but then a = maxL over T changes. Hmm.

Let's think: if i ∈ S1 and i ∈ T, i.e., op i is "counted twice", then removing it from T: T' = T \ {i}, a' = max over T' of L ≤ a, b' = min over T' of R ≥ ... hmm b' could increase. Hmm, coverage: T' covers [1,a'-1] ∪ [b'+1,N] where a' = max_{T'} L, b' = min_{T'} R. Since we removed the op with max L (i), a' < a potentially, so the gap grows to [a', b]. But S1 includes i = [L_i, R_i] = [a, R_i] which covers [a, R_i] ⊇ [a, b] (since b ≤ R_i as b = min R over T and i ∈ T). And [a', a-1] is covered by T'? Coverage from T' = [1,a'-1] ∪ [b'+1, N]. Is [a', a-1] ⊆ [1,a'-1]? No, a' ≤ a-1 possible. Hmm, [a', a-1]: a' is the max L in T'. Is a' ≤ ... hmm, we need [a', a-1] covered by T' ∪ S1. S1 includes i = [a, R_i], which doesn't cover [a',a-1]. So not obviously fine.

This is getting messy. Let me think about the problem completely differently, aiming for a cleaner algorithm.

CLEAN APPROACH IDEA: Think of the problem as covering [1,N] with ops. Let's think about the optimal solution's structure in terms of a "left part" and "right part".

Observation: type-2 ops cover prefix + suffix. type-1 ops cover an interval. So the total coverage: Let's think about the leftmost covered position and the structure...

Alternative CLEAN IDEA: Since each op contributes either I_i or its complement, and the union must be [1,N], let's think about the complement: the union of complements... Hmm, using De Morgan: [1,N] = ∪ chosen sets ⟺ ∩ complements = ∅ ⟺ ∩ (complement of chosen set) = ∅. Complement of type-1 choice = outside I_i; complement of type-2 choice = I_i. So: ∩_{i∈S} (outside choice) = ∅, i.e., ∩_{i ∈ S1} (complement of I_i) ∩ ∩_{i∈S2} I_i = ∅.

So the condition is: there's no point p that is outside all type-1 intervals and inside all type-2 intervals.

So: the union of type-1 intervals ∪ (stuff) ... equivalently: (∪_{i∈S1} I_i) ∪ (∪_{i∈S2} complement(I_i)) = [1,N]. Yes that's what we had.

Let's think about the intersection form: ∩_{i∈S1} I_i^c ∩ ∩_{i∈S2} I_i = ∅. Since ∩_{i∈S2} I_i = [maxL, minR] = G, and ∩_{i∈S1} I_i^c = [1,N] \ ∪ I_i. So condition: ([1,N] \ ∪_{S1} I_i) ∩ G = ∅, i.e., G ⊆ ∪_{S1} I_i. Same as before.

OK so let's think about the algorithm again. Let me think about the structure: answer = min over (a, b) of [w(a,b) + cover(a,b)] where cover(a,b) = min # ops to cover [a,b] (type-1), and w(a,b) = min # type-2 ops such that maxL ≥ a and minR ≤ b.

Let's define things in terms of "the gap [a,b] must be covered". Let's think about which (a,b) pairs are worth checking. 

Insight: WLOG the type-1 cover of [a,b] uses a chain of intervals; the first interval has L ≤ a and the last has R ≥ b. So we can think of the chain: the gap is determined by the chain's coverage. Alternatively, think of the reverse: the type-1 chain covers [a,b], and the type-2 ops need maxL ≥ a, minR ≤ b.

Let's flip it: choose the type-1 chain first (cost k), covering [a', b'] (its "span"), then the type-2 ops must satisfy maxL ≥ a and minR ≤ b for some [a,b] ⊆ [a',b']... wait, no: we need the type-1 intervals to cover the gap [a,b], which means [a,b] ⊆ ∪ I_i. But the union might be disconnected! Then the gap [a,b] can't be covered if it spans a hole. So effectively [a,b] ⊆ some "component" of the union... Hmm, but actually more precisely: [a,b] ⊆ ∪_{S1} I_i. Since [a,b] is an interval, it must be within one connected component of the union.

So: answer = min over type-1 sets S1 and type-2 sets S2 with the union condition. Let's think of the total structure:

The final coverage = (∪_{S1} I_i) ∪ ([1, a-1] ∪ [b+1, N]) where a = max_{S2} L, b = min_{S2} R.

For this to be [1,N]: every p must be in ∪_{S1} I_i or p < a or p > b. So: [a,b] \ (∪_{S1} I_i) = ∅ — wait not exactly: p ∈ [a,b] and p ∉ ∪I_i → uncovered. So we need [a,b] ⊆ ∪_{S1} I_i. Yes.

So: answer = min over S2 (|S2| ≤ 2 effectively) and S1 with [a(S2), b(S2)] ⊆ ∪_{S1} I_i, of |S1| + |S2|.

Now, note that S2 with a = max L and b = min R: to make the constraint easy we want [a,b] small. 

Let's now think about the algorithm: iterate over the choice of S2 (size 0, 1, or 2 - but with specific structure), and for each compute the min |S1| = min number of intervals covering [a,b].

The pairs (i,j) for S2 of size 2: gap = [max(L_i,L_j), min(R_i,R_j)].

Hmm, here's a thought: for S2 of size 2 with gap [a,b], note that the gap is the intersection of I_i and I_j. Now, min # intervals to cover the intersection: we could use... hmm.

Let's think about the following: consider the pair (i,j) with L_i ≥ L_j and R_j ≤ R_i (so gap = [L_i, R_j]). Consider the alternative S2 = {i} alone with gap [L_i, R_i] ⊇ [L_i, R_j]. For S1 to cover [L_i,R_i], it must cover [R_j+1, R_i] too. So if S1 (covering [L_i,R_j]) plus one more op covers [R_j+1,R_i]... cost |S1|+1+1 = |S1|+2 = same cost. So if we're willing to consider "cover [L_i,R_i] with |S1|+1 intervals", we get the same cost. Hmm.

So maybe the following algorithm works: answer = min(A, min_i [1 + minCover_excl_i([L_i,R_i])], and the S2=2 case). For the S2=2 case, we need to handle pairs. Hmm.

Let me try to find the structure of the optimal solution for the S2=2 case. Since cost = 2 + |S1| and gap = intersection of two ops. Note: the gap G = [a,b] = [max(L_i,L_j), min(R_i,R_j)]. Hmm.

Alternative idea: think about the problem as: min over k of feasibility. For a given budget k, is it feasible? Feasibility check might be easier: 

Feasible(k)? We choose ≤ k ops. Hmm. Let's think: for k ops, we want to cover [1,N]. Let's think about the structure: the type-2 ops define a gap, type-1 ops cover it. Hmm.

Let's think about the "necessary and sufficient" condition in a different way:

The solution is feasible iff for every position p, covered. Let's define the ops sorted by L. Hmm.

Let me think about small cases to find the pattern. Consider the following: We need position 1 covered: either ∃ type-1 op with L=1, or ∃ type-2 op with L ≥ 2. Similarly position N: ∃ type-1 op with R=N, or ∃ type-2 op with R ≤ N-1.

Hmm, let me look at this from the perspective of an intended solution that's O(M log M). Let me think about what natural algorithm gives the answer.

IDEA: Think of the problem as: we need to cover [1,N]. Let's do a greedy from the left with the ability to "jump". Hmm.

Let me think about a DP over the sorted critical points: Let's define the positions 1 and N+1 as boundaries. 

Alternative IDEA: think about the problem as a shortest path where nodes are "states" = (which end covered). Hmm.

Let's think about the structure of the optimal solution once more, but now think about it as covering [1,N] with a union that includes a prefix [1,a-1] and suffix [b+1,N] from type-2 ops.

Reformulate: we need to cover [1,N]. Equivalently: cover [a,b] with type-1 ops where [a,b] is the gap, and we pay |S2| for having the gap be [a,b] (1 or 2 ops). To make [a,b] as small as possible we want ops with large L and small R.

Hmm, here's a cleaner way to think about the whole thing:

Answer = min over choices:
1. Type-1 only: cover [1,N]: cost = c([1,N]).
2. Use type-2 ops to handle the ends: cost = |S2| + c([a,b]) where [a,b] is covered by the type-2 complement... 

Let's define: for each op i, using it as type-2 leaves gap [L_i, R_i]. Using two ops leaves the intersection. In general, using a set S2 leaves gap = [max L, min R].

Now the key question: how to compute min efficiently.

Let me think about the following approach: iterate over a (the gap start) from the set of L values (and 1). For each a, we need the best b. For a fixed a, the cost is: w(a, b) + c([a,b]). Note that as b increases, c([a,b]) is non-decreasing (harder), and w(a,b) is non-increasing (easier to find op with R ≤ b). Hmm, so it's a trade-off. For each a, we could compute for each candidate b ∈ {R_j : R_j ≥ a} ∪ {N} the cost, but that's O(M) per a → O(M^2).

Need to be smarter. Let's think about the structure of the optimal chain.

Insight: In the optimal solution, consider the type-1 chain covering [a,b] and the type-2 ops. Total = |S2| + chain. Hmm.

Let's think about the problem as a shortest path in a graph where nodes are "positions" and we move right. Actually here's a thought: let's think of the problem in terms of the following DP:

Define D[p] = min cost to cover [1,p] using... no, the type-2 ops are global.

Hmm, let's think about the reverse: define the answer as: min over (a,b) of [w(a,b) + c([a,b])]. 

Let's think about c([a,b]): the standard greedy. Now note that c([a,b]) as a function of a for fixed b: non-increasing? As a decreases, harder: c([a,b]) non-decreasing as a decreases. Hmm.

Let's think about the following: since the type-2 ops give the prefix [1,a-1] and suffix [b+1,N], and the type-1 ops cover [a,b], maybe we can think of the whole thing as: the type-1 ops cover an interval [a',b'] ⊇ [a,b]... 

Alternatively, think about a DP where we process the ops sorted by L and build the chain from left, and separately handle the type-2 ops at the ends. Hmm.

Let me try to think about the problem as follows: 

Total cost = |S1| + |S2|. Let's think about the optimal solution. Let's define the chain of type-1 ops: it covers [a,b]. Note that we can assume the chain's intervals cover exactly [a,b] with the first interval having L ≤ a and last having R ≥ b.

Now, given the chain (say k intervals covering [a',b'] where a' = min over chain of L... hmm, the chain covers [a,b]; the actual span covered could be larger), the type-2 ops need maxL ≥ a and minR ≤ b. Given the chain, the minimal |S2|: 1 if ∃ op with L ≥ a, R ≤ b; else 2 if (∃ op with L ≥ a) and (∃ op with R ≤ b). Note: we could also use chain ops as type-2? No, they're used as type-1.

So: answer = min over chains [with cost k] and [a,b] ⊆ chain coverage, of k + w(a,b) where w depends on (a,b) and the ops not in the chain.

Hmm, I think a cleaner way: think about it as choosing the gap [a,b] and then computing min cover. Let's bound the number of relevant (a,b) pairs.

Since gap = [max L over S2, min R over S2], and |S2| ≤ 2:
- |S2| = 0: gap = [1,N].
- |S2| = 1: gap = [L_i, R_i].
- |S2| = 2: gap = [max(L_i,L_j), min(R_i,R_j)].

For |S2|=2: Let's sort by L. Suppose L_i ≥ L_j (gap starts at L_i). Then b = min(R_i,R_j). To have a small gap we want R_j small. But also we want the gap coverable cheaply.

Hmm, here's an idea to reduce the pairs: for |S2| = 2 with gap [a,b]: note that the gap [a,b] ⊆ [a, R_i] = I_i and ⊆ I_j. So any op that covers [a,b]... 

Alternative: Let's think about the problem as: minimize the number of ops. Let's think about a solution with cost K. Then K ops cover [1,N]. Let's think about K being small: we could think about BFS over... no.

Let me try to search my memory once more. The problem: "There is an integer sequence x initialized to 0... M operations, each (L,R), choose op 0/1/2... minimize cost to make all 1". I believe this is AtCoder ARC 148 E? or ABC 297 F? Hmm. Actually, maybe it's "ARC 156 E"? Let me think about the answer approach: maybe the intended solution is:

The answer is at most 2 unless... hmm, let's test: can the answer be large? Let's construct: N=1000, ops: all intervals [L,R] with L ≥ 2 and R ≤ 999, arranged so that any single op's gap [L,R] is expensive to cover. Hmm. Let's try: ops = [300,700] for all... no, all identical: type-2 of one leaves gap [300,700] coverable by another op as type-1 → cost 2.

To prevent: we want that for every op i, [L_i,R_i] cannot be covered by the other ops cheaply. E.g., ops are "staircase": [2,400],[3,401],...,[300,700]? Then for op i = [2,400]: gap = [2,400]; cover with others: [3,401] covers [3,400] but not 2. Need op with L ≤ 2: only op1. So [2,400] needs: op with L=2 (itself) → excluded. So minCover_excl([2,400]) = INF? Other ops have L ≥ 3, so position 2 uncovered → INF. Similarly for op [300,700]: need R ≥ 700: only itself → INF. For middle ops: gap [L_i,R_i], cover with others: [L_i - 1, R_i - 1] covers [L_i, R_i-1] and [L_i+1, R_i+1] covers [L_i+1,R_i]: so 2 ops → cost 3. Also pairs: two ops i,j: gap = intersection. E.g., ops [2,400] and [300,700]: intersection [300,400], cover with 1 op? Is there an op covering [300,400]: [300,700] is j (excluded)... [299,699] if it exists covers [300,400] ✓. So cost 3. Hmm, so with the staircase, answer might be 3.

Let's try to force 4+: we need every pair's intersection to need ≥ 2 ops to cover, and every single op's gap to need ≥ 3 ops... With the staircase, using two ops i,j with |i-j| large, the intersection is small and covered by 1 op. Hmm.

Let's think about whether the answer can exceed 3. Suppose answer = 4: means no 3-op solution. Hmm. Consider ops = [1,2],[3,4],[5,6],... partitioning N. Then type-1 all: cost M/2. Type-2 of one: gap = that pair, coverable by itself only (excluded) → hmm, gap [1,2] covered by op [1,2] only → but it's used as type-2 → INF. Type-2 of two ops: e.g., [1,2] and [3,4] as type-2: coverage [2,N]∪[1,2] = [1,N] ✓ cost 2! (Two disjoint intervals as type-2 cover everything.) So answer 2.

To force high answers we need overlapping ops. Since disjoint pair → answer 2, all ops must pairwise intersect → common point c. Then, all ops contain c. Now consider using the op with max L as type-2 (call it P with L_P = a), gap = [a, R_P]. And the op with min R (Q with R_Q = b ≤ ... since all contain c, b ≥ c and a ≤ c so a ≤ c ≤ b). So gap = [a,b] ∋ c always (if we use only one op, gap = [L_i,R_i] ∋ c).

So with all ops containing c, the gap always contains c, and we need type-1 ops to cover the gap, which includes c. Fine, and cost = 1 + cover([L_i,R_i]) or 2 + cover([max(L_i,L_j), min(R_i,R_j)]).

Hmm, so the question is whether we can force a large answer with all ops containing a common point c. Let's think: positions 1 and N need covering. Type-1 ops contain c so they cover 1 only if L=1 and N only if R=N. Let's say no op has L=1 or R=N. Then 1 must be covered by a type-2 op with L ≥ 2 → and similarly N by a type-2 op with R ≤ N-1. Actually the max-L op P: if L_P ≥ 2 then P covers 1. And min-R op Q: if R_Q ≤ N-1 then Q covers N.

Now let's think about covering the middle: the gap [a,b] = [L_P, R_Q] (using both P and Q as type-2, cost 2) must be covered by type-1 ops (excluding P,Q). Hmm, and note the gap contains c.

To make the answer large: we want cover([L_P, R_Q] excluding P,Q) to be large. Hmm, but also we want all ops to contain c.

Let's try: N = 1000, c = 500. Ops: intervals [L,R] with L ≤ 500 ≤ R. Let's have ops: [2, 999] (the widest, call it W), and others: [100,900],[200,800],... nested. Then using the narrowest as type-2: gap covered by wide ones → cost 2.

To prevent nesting we need "staircase" shapes but they all contain c: e.g., [400,600], [300,550], [500,700], ... Let's think: ops all contain c=500. Let's take ops: O_k = [500 - k, 500 + f(k)]? Hmm.

Let's think about it theoretically: all ops contain c. Consider using ops as type-2: gap always contains c. Suppose we use 2 ops as type-2: gap = intersection containing c. Cover it with type-1 ops: these ops all contain c, so the chain covering the gap: any single op containing the gap covers it. So the answer is ≤ 3 if there exist 2 ops i,j (as type-2) and one other op k that contains the intersection [max L, min R]. Since all ops contain c... For the answer to be ≥ 4, we'd need: for every pair (i,j) and every other op k, k doesn't contain [max(L_i,L_j), min(R_i,R_j)], and similarly for the 1-op cases (need 3+ ops to cover a gap).

Hmm, let's try to construct with ops: A = [1, 1000]?? no L=1 makes it easy. Let's set N=1000 and ops all containing 500, with L ∈ [2,500], R ∈ [500,999].

Say ops: [2,999] (W), [400,999], [2,600], ... Let's think about the minimum: we want to force ≥ 4. Consider ops: X1 = [2,501], X2 = [499,999]. Hmm, do they intersect? [499,501] yes. Their intersection = [499,501]. Is there another op containing [499,501]? If yes, cost 3. Let's add ops: X1=[2,501], X2=[499,999], X3=[3,502], X4=[498,999], ... The intersection of X1 and X2 = [499,501]. Ops containing [499,501]: need L ≤ 499 and R ≥ 501: X1 has R=501 ✓ L=2 ✓ but X1 is used as type-2. X4 = [498,999]: contains [499,501] ✓. So cost 3.

It's hard to avoid having an op that contains the intersection. Because: the intersection [maxL, minR] = [a,b] with a ≤ c ≤ b. Any op k with L_k ≤ a and R_k ≥ b contains it. Since a = max L and b = min R over the pair (i,j)... For a third op k: L_k ≤ a means L_k ≤ max(L_i,L_j), and R_k ≥ b = min(R_i,R_j). Hmm, we can design ops such that for any triple, the third doesn't contain the intersection of the other two. E.g., ops ordered so that both L and R increase: L_1 < L_2 < ... and R_1 < R_2 < ... Then intersection of i<j = [L_j, R_i] (needs L_j ≤ R_i). And an op k containing [L_j, R_i] needs L_k ≤ L_j (so k ≤ j) and R_k ≥ R_i (so k ≥ i). So k ∈ [i,j]. If k = i or j, excluded (used as type-2). So k strictly between i and j. If we have only 2 ops... Let's think: with ops sorted increasing in both L and R (a "staircase"), pairwise intersecting requires L_j ≤ R_i for i<j. And all contain c requires L_1 ≤ c ≤ R_m... hmm, common intersection = [L_m, R_1] nonempty iff L_m ≤ R_1.

So consider the staircase: ops O_1..O_M with increasing L and increasing R, all containing c: L_M ≤ R_1. Then for any pair i<j: intersection = [L_j, R_i], and an op containing it must be O_k with L_k ≤ L_j and R_k ≥ R_i, i.e., i ≤ k ≤ j. So if j = i+1, no op strictly between → can't cover intersection with a third op. So cost for pair (i,i+1) = 2 + minCover([L_{i+1}, R_i]) where minCover needs ops excluding i,i+1: ops with L ≤ L_{i+1} are O_1..O_i (excl. O_i → O_1..O_{i-1}), and their R: max R among O_1..O_{i-1} = R_{i-1} < R_i. So to cover point R_i we need an op with R ≥ R_i and L ≤ R_i: O_i (excluded) or O_{i+1} (excluded)... So actually [L_{i+1}, R_i] cannot be covered at all by ops outside {i,i+1}? Hmm, unless multiple ops. Wait, we need to cover the interval [L_{i+1}, R_i]. Ops O_k with k ≤ i have L ≤ L_{i+1} but R ≤ R_i; the ones with k ≤ i-1: they cover up to R_{i-1}. Ops O_k with k ≥ i+1 have L ≥ L_{i+1} but might not cover the left part... Let's see: we need to cover [L_{i+1}, R_i]. O_{i+1} = [L_{i+1}, R_{i+1}] covers it entirely but is excluded. O_{i+2} covers [L_{i+2}, R_{i+2}] which covers part. Hmm, so covering [L_{i+1}, R_i] with ops outside {i,i+1}: O_{i+1} excluded, so position L_{i+1} must be covered by an op with L ≤ L_{i+1}: only O_1..O_i, excluding O_i → O_1..O_{i-1}, with R ≤ R_{i-1}. If R_{i-1} ≥ L_{i+1} then it covers [L_{i+1}, R_{i-1}]. Then continue... it's possible if R_{i-1} ≥ L_{i+1} etc. Hmm, so the chain could cover the gap [L_{i+1}, R_i] using several ops from outside — but that's a chain covering from L_{i+1} to R_i using ops O_1..O_{i-1} and O_{i+2}.. Hmm, O_{i+2} has L_{i+2} > L_{i+1} so it can cover the right part. But position R_i needs R ≥ R_i: O_{i+1} or beyond: O_{i+2} has R_{i+2} > R_i ✓ and L_{i+2}: is L_{i+2} ≤ R_i? For the chain to reach R_i... Since all ops contain c and L increasing, R increasing: L_{i+2} ≤ c ≤ ... and R_i ≥ c (since all contain c). So L_{i+2} ≤ c ≤ R_i ✓. So O_{i+2} covers [L_{i+2}, R_i] at least. And the left part [L_{i+1}, L_{i+2}-1] needs covering by ops with R ≥ L_{i+2}-1 and L ≤ ...: ops O_1..O_{i-1} have R ≤ R_{i-1}; need R_{i-1} ≥ L_{i+2}-1. Possible. Hmm, this is getting complicated. Let's just try to construct a concrete large-answer example mentally:

Take ops: O_k = [k, k+1] for k = 1..M? These are pairwise... [1,2] and [3,4] disjoint → answer 2. No good.

Take ops that all contain c=500: O_k = [500-k, 500+k'] hmm.

Let's try: O_k = [500 - k, 999] for k=1..M (L decreasing, R fixed). Then all contain... common intersection = [500-M, 999]. These are nested: [500-1,999] ⊂ [500-2,999] ⊂ ... So the widest is O_M. Using O_1 (narrowest) as type-2: gap = [499,999], covered by O_M (type-1) → cost 2. Not good.

Hmm. Since all ops contain c, using the narrowest as type-2 and any op containing the gap... The gap = [L_i,R_i] for the chosen op i; any op k with L_k ≤ L_i and R_k ≥ R_i contains it. So to force large answer, we need: for every op i, no other op contains [L_i,R_i]. With all containing c, that means: for every i, no other op k with L_k ≤ L_i and R_k ≥ R_i. I.e., sorting by L increasing, R must be... if L_k ≤ L_i then R_k < R_i (for k≠i). So: for any two ops with L_k ≤ L_i, R_k < R_i. So R is strictly increasing with L (ties in L: if L_k = L_i then R_k < R_i... and also R_i < R_k needed? No: for pair (i,k) with equal L, we need both: (k,i): L_k ≤ L_i → R_k < R_i; and (i,k): L_i ≤ L_k → R_i < R_k. Contradiction. So no two ops have equal L.) So: sort ops by L strictly increasing; R strictly increasing too? We need: for k < i (L_k < L_i): R_k < R_i. Yes so R strictly increasing. So the staircase with L_1 < L_2 < ... and R_1 < R_2 < ...

And pairwise intersecting (else answer 2): need L_i ≤ R_j for i<j... wait we need all ops pairwise intersecting to avoid the disjoint-pair answer 2: intersection of O_i, O_j (i<j) = [L_j, R_i] nonempty iff L_j ≤ R_i. Since all contain c, this holds automatically: L_j ≤ c ≤ R_i ✓. OK.

And also common point c: L_M ≤ c ≤ R_1.

Now, the answer with such a staircase: For any op i as type-2: gap = [L_i, R_i]. Cover with other ops: ops O_1..O_{i-1} have L < L_i, R < R_i; ops O_{i+1}.. have L > L_i, R > R_i. To cover [L_i,R_i]: position L_i needs an op with L ≤ L_i: O_1..O_{i-1} (max R = R_{i-1}) or... O_i excluded. So if i = 1, position L_1 can only be covered by O_1 (excluded) → INF. If i ≥ 2: use O_{i-1} covering [L_{i-1}, R_{i-1}] ⊇ [L_i, min(R_{i-1},R_i)] = [L_i, R_{i-1}] (since R_{i-1} < R_i). Then remaining [R_{i-1}+1, R_i]: need ops covering. O_{i+1} covers [L_{i+1}, R_{i+1}] ⊇ [L_{i+1}, R_i] if L_{i+1} ≤ R_{i-1}+1. Hmm, so it might be coverable with 2 ops: O_{i-1} and O_{i+1}, if L_{i+1} ≤ R_{i-1}+1. So to force large cover, we need gaps between them: L_{i+1} > R_{i-1} + 1 for all i? But then L_{i+1} > R_{i-1} + 1 and L_i ≤ ... hmm, but all ops contain c, so L_{i+1} ≤ c ≤ R_{i-1} for i ≥ 2 (R_{i-1} ≥ c). So L_{i+1} ≤ c ≤ R_{i-1} → L_{i+1} ≤ R_{i-1}, so the chain can proceed. Hmm! So with all ops containing c, we have L_{i+1} ≤ c ≤ R_{i-1}, so O_{i-1} covers [L_i, R_{i-1}] and O_{i+1} covers [L_{i+1}, R_{i+1}] ⊇ [R_{i-1}+1, R_i] (since L_{i+1} ≤ c ≤ R_{i-1} < R_{i-1}+1 and R_{i+1} > R_i ✓). So cost = 1 + 2 = 3 for any i ≥ 2 (with i-1 ≥ 1, i+1 ≤ M). 

And for pairs (i,j) as type-2: cost 2 + cover of intersection. The intersection [L_j, R_i] (i<j) or [L_i,R_j] (i<j, but max L = L_j, min R = R_i) = [L_j, R_i]. Cover with ops outside {i,j}: need L ≤ L_j: O_1..O_{i-1} (if we exclude O_i) hmm. Actually we need to cover [L_j,R_i] which contains c. Ops O_k with k ≤ i-1 have R < R_i but R_{i-1} ≥ c ≥ L_j → O_{i-1} covers [L_j, R_{i-1}] but maybe not up to R_i. Then O_{i+1}: covers [L_{i+1}, R_{i+1}] ⊇ [L_{i+1}, R_i] if L_{i+1} ≤ L_j... but L_{i+1} > L_j (since j ≥ i+1 → L_{i+1} ≥ L_{j}? if j = i+1 then L_{i+1} = L_j, but that op is excluded (j is used as type-2)). Hmm so for j = i+1: need to cover [L_{i+1}, R_i] with ops outside {i, i+1}: O_{i-1} covers [L_{i-1}, R_{i-1}] ⊇ [L_{i+1}, R_{i-1}] (if L_{i+1} ≤ R_{i-1} ✓). Then need [R_{i-1}+1, R_i]: ops with R ≥ R_i: O_{i+1}, O_{i+2}, ... (excluding O_{i+1}); take O_{i+2}: covers [L_{i+2}, R_{i+2}] ⊇ [L_{i+2}, R_i] if L_{i+2} ≤ R_{i-1}+1. Hmm, if L_{i+2} > R_{i-1}+1, we'd need more ops or a different approach. So yes, with a carefully chosen staircase, we might force a larger answer. But wait, all ops contain c so L_{i+2} ≤ c ≤ R_{i-1} → L_{i+2} ≤ R_{i-1} < R_{i-1}+1 ✓. So O_{i+2} works → cost 2 + 2 = 4, but the single-op case gave 3. So min = 3.

Hmm interesting. So in the "all ops contain c" case, the answer seems to be ≤ 3 typically? Let's see: with all ops containing c and no two ops with L equal... Hmm, we derived that if the answer is ≥ 4, then for every op i, no other op contains [L_i,R_i] (else cost 2 via i as type-2 + container as type-1) — wait, we need i ≥ 2 for that argument. Hmm, let's redo: if some op k contains [L_i,R_i] (k≠i), then cost ≤ 1 + 1 = 2. And if there's a disjoint pair, cost ≤ 2. And if some op is [1,N], cost ≤ 1. So for the answer to be ≥ 3, we need: no op contains another's interval, no disjoint pair, no op equal [1,N]. Then all ops pairwise intersect → common point c → and the staircase property (L distinct, and L_k ≤ L_i → R_k < R_i). Then, as shown, for i ≥ 2 (and i ≤ M-1): cost ≤ 1 + 2 = 3. If M = 1: the single op [L,R]: if it's [1,N] cost 1; else... using it as type-2: gap [L,R] can't be covered → INF; type-1: only covers [L,R] ⊊ [1,N] → INF. So M=1 → answer 1 or -1.

If M = 2: ops O_1, O_2 with L_1 < L_2, R_1 < R_2 (staircase). Common point c ∈ [L_2, R_1]. Cost options: type-1 both: covers [L_1,R_2] — covers [1,N] iff L_1=1, R_2=N. Type-2 O_1 + type-1 O_2: coverage [1,L_1-1]∪[R_1+1,N] ∪ [L_2,R_2]: need [L_1,L_2-1] covered: L_2 ≥ ... hmm [L_1, L_2 - 1] ⊆ [L_2,R_2]? No. Covered by type-2 O_1? Only if < L_1. So need L_1 = L_2 — no. Hmm, so need R_1 + 1 ≤ L_2 (disjoint, contradicts) or L_2 ≤ L_1. So infeasible unless... Actually wait, also [R_1+1, N] vs type-2 O_1 covers [R_1+1,N] ✓. So uncovered: [L_1, L_2 - 1] (nonempty since L_1 < L_2) → infeasible. Similarly other combos. So M=2 with staircase: only type-1 both works (if L_1=1,R_2=N) → cost 2.

Hmm, so for M ≥ 3 with the staircase and no containment: is the answer always ≤ 3? Let's check: take i=2 (if M ≥ 3): cost ≤ 1 + 2 = 3 as shown (using O_1 and O_3 as type-1 to cover gap [L_2,R_2] — wait let me redo: i=2 used as type-2, gap = [L_2,R_2]. Cover with O_1: [L_1,R_1] ⊇ [L_2, R_1] since L_1 < L_2 ≤ c ≤ R_1 ✓ (need L_1 ≤ L_2 ✓ and R_1 ≥ R_1 ✓). Then remaining [R_1+1, R_2]: O_3 = [L_3,R_3] with L_3 ≤ c ≤ R_1 → covers [L_3,R_3] ⊇ [R_1+1,R_2] iff L_3 ≤ R_1+1 ✓ (L_3 ≤ c ≤ R_1) and R_3 ≥ R_2 ✓. Great, cost 3.

So for M ≥ 3 and staircase-with-no-containment, answer ≤ 3. And if M ≥ 3 with some containment, answer ≤ 2. And disjoint pair → ≤2. So the answer is at most 3?!

Wow. Let's double check the claim "no containment + pairwise intersecting → staircase". We have: for all i≠k, I_k ⊉ I_i. Given two intervals with a common point (they intersect). Suppose L_1 ≤ L_2. Then I_1 ⊉ I_2 requires R_1 < R_2. So sorting by L increasing, R is strictly increasing. Yes (assuming all L distinct; if L_1 = L_2 then neither contains the other requires R_1 < R_2 and R_2 < R_1, contradiction, so all L distinct).

And pairwise intersecting (no disjoint pair) → by Helly, common point c. So L_i ≤ c ≤ R_i for all i. Then for the op with the second smallest L (i.e., the second in sorted order), O_1 and O_3 (sorted order) cover its interval... let's re-verify with sorted order O_1 ⊲ O_2 ⊲ ... (L_1 < L_2 < ... , R_1 < R_2 < ...). Use O_2 as type-2: gap = [L_2, R_2]. O_1 = [L_1, R_1]: covers [L_2, R_1] (since L_1 < L_2 and R_1 ≥ c ≥ L_2; and R_1 < R_2). O_3 = [L_3, R_3]: covers [R_1+1, R_2] since L_3 ≤ c ≤ R_1 < R_1 + 1 and R_3 > R_2 ✓. So gap covered. Cost = 1 + 2 = 3. Requires M ≥ 3.

So the answer is at most 3 (or 1 or 2 or -1 or larger?). Hmm wait, but I should double check the case analysis: the cases were:
- If some op is [1,N]: answer 1.
- Else if some op's interval contains another op's interval: answer ≤ 2 (op contained → use it as type-2? wait let me recheck: if I_i ⊆ I_k (k ≠ i): use O_i as type-2: coverage = [1,N] \ [L_i,R_i]. Then use O_k as type-1: covers [L_k,R_k] ⊇ [L_i,R_i]. Union = [1,N] ✓. Cost 2 ✓.)
- Else if two ops are disjoint: answer ≤ 2 (both as type-2: coverage = ([1,N]\I_i) ∪ ([1,N]\I_j) = [1,N] since I_i ∩ I_j = ∅ ✓).
- Else all ops pairwise intersect and no containment → answer ≤ 3 (as shown, if M ≥ 3). If M = 2, then... we showed answer is 2 if L_1=1 and R_2=N (and it's the only possibility), else -1. Hmm wait, M=2: with L_1 < L_2, R_1 < R_2 (no containment, intersecting). Options: both type-1: covers [L_1,R_2] = [1,N] iff L_1=1, R_2=N. Type-2 combos: as analyzed, [L_1, L_2 -1] uncovered... let me recheck all 4 combos:
  - O_1 type2, O_2 type1: coverage [1,L_1-1]∪[R_1+1,N]∪[L_2,R_2]. Uncovered: [L_1, L_2-1] (since L_1 ≥ 1; if L_1 = 1 then nothing). Also need R_1+1 ≤ L_2 for full coverage... So if L_1 = 1: coverage = [1,0]∪[R_1+1,N]∪[L_2,R_2] = need R_1+1 ≤ L_2 → disjoint, contradiction with intersecting. Hmm, so uncovered [R_1+1, L_2-1] if R_1+1 < L_2, which is empty iff R_1 ≥ L_2 - 1, i.e., they intersect (R_1 ≥ L_2 means overlap by ≥ 1... let's see intersecting means max(L_1,L_2) ≤ min(R_1,R_2) → L_2 ≤ R_1). So if L_2 ≤ R_1 then coverage: [1,L_1-1] ∪ [R_1+1,N] ∪ [L_2,R_2]: is everything covered? Position p in [L_1, R_1]: if p ≥ L_2 then covered by O_2 type1 ✓ (since L_2 ≤ p ≤ R_1 ≤ R_2). If p < L_2: p ∈ [L_1, L_2 - 1] and p < L_2 ≤ R_1 → not covered by O_2; covered by O_1 type2 only if p < L_1 → no. So uncovered [L_1, L_2-1], nonempty since L_1 < L_2. So infeasible unless L_1 = L_2 (no). So this combo fails.
  - Similarly others fail. So M=2 → answer 2 if L_1=1,R_2=N else -1. Consistent with "≤3".

So the answer ∈ {1, 2, 3, -1}. 

Wait, but that contradicts my earlier "staircase" example where I thought answer could be larger... Let me re-examine the example: N=100, ops [1,10],[5,20],[5,7],[8,10]. Here [5,7] ⊆ [5,20] → containment → answer ≤ 2? Let's check: I_i = [5,7] ⊆ I_k = [5,20]: use [5,7] as type-2: coverage [1,4]∪[8,100]; then [5,20] as type-1 covers [5,20] ⊇ [5,7] ✓ → union = [1,20]∪[8,100]... wait [1,4] ∪ [5,20] ∪ [8,100] = [1,100] ✓. Yes! Cost 2. I previously missed this option (I only considered T={i} with i=[1,10] or [5,20]). Great, so the answer is ≤ 3 always.

Hmm nice. So the answer is small: 1, 2, 3, or -1. That makes the algorithm much simpler! Let's now design the algorithm to find the min among 1, 2, 3, or -1 (if none works).

Wait, but I should double check the claim that answer ≤ 3 always when feasible, more carefully. The case analysis:

Let S = set of ops. Cases:
1. ∃ op i with L_i=1, R_i=N → answer 1.
2. If not, but the answer is achievable, then... we want to show answer ≤ 2 or ≤ 3.
   Sub-case 2a: ∃ pair (i,k), i≠k with I_i ⊆ I_k → answer 2 (shown).
   Sub-case 2b: ∃ disjoint pair → answer 2 (shown).
   Sub-case 2c: no containment, no disjoint pair → all pairwise intersect → common point c; sorted L increasing, R strictly increasing. If M ≥ 3 → answer ≤ 3 (shown). If M ≤ 2 → answer 2 only if [1,N] present as shown; else -1.

Hmm, but wait: in sub-case 2c with M ≥ 3, we need M ≥ 3 to have O_1, O_2, O_3 distinct. If M ≥ 3 but... yes fine.

Hmm, but hold on: in sub-case 2c, what if M ≥ 3 but some ops are identical? Identical intervals → containment (I_i ⊆ I_k with i≠k) → sub-case 2a. Fine.

So: answer ∈ {1,2,3,-1}. Now let's design an algorithm to determine the exact answer.

Approach: check feasibility for cost 1, then 2, then 3, then -1. Or better: directly compute.

Let's think about how to check each:

Answer = 1 iff ∃ op with [1,N].

Answer ≤ 2: we need to determine if there's a 2-op solution. The 2-op solutions:
 (a) Two type-1 ops covering [1,N]: need ∃ op with L=1, ∃ op with R=N, and the union of all chosen... wait, exactly 2 ops of type 1: their union must be [1,N]. Since each is an interval, the union of two intervals = [1,N] requires one to start at 1 and the other to end at N and they must overlap or touch: intervals [1,r] and [l,N] with l ≤ r+1. So condition: ∃ i,j (possibly i=j? if i=j then it's [1,N] → answer 1 case) with L_i=1, R_j=N, and (R_i ≥ L_j - 1). Since L_i = 1 ≤ ... condition: R_i ≥ L_j - 1 and R_j ≥ 1. So: exists i with L_i=1 and j with R_j=N such that R_i ≥ L_j - 1.
 (b) One type-2 + one type-1: type-2 op i (coverage [1,L_i-1]∪[R_i+1,N]) and type-1 op j ([L_j,R_j]) → union = [1,N] requires [L_i, R_i] ⊆ [L_j,R_j] (since the type-1 must cover the gap [L_i,R_i] entirely) → I_i ⊆ I_j. So condition: ∃ i≠j with I_i ⊆ I_j.
 (c) Two type-2 ops: coverage = [1,maxL-1] ∪ [minR+1,N] = [1,N] requires maxL - 1 ≥ minR + 1 - ... let's compute: need [1,maxL-1] ∪ [minR+1,N] = [1,N] → need maxL - 1 + 1 ≥ minR + 1, i.e., maxL ≥ minR + 1, i.e., maxL > minR. With two ops i,j: maxL = max(L_i,L_j), minR = min(R_i,R_j). Condition: max(L_i,L_j) > min(R_i,R_j). This means the intervals are disjoint ✓ (matches sub-case 2b). Actually let's verify: two intervals [a,b],[c,d] disjoint iff b < c or d < a. max(a,c) > min(b,d): if disjoint (b<c): max(a,c) ≥ c > b ≥ min(b,d) ✓. If intersecting: max(a,c) ≤ min(b,d) ✓. So yes equivalent to disjoint.

So answer ≤ 2 iff:
 - ∃ i,j with L_i=1, R_j=N, R_i ≥ L_j - 1 (including the case i=j which means [1,N] → but that's answer 1; well if i=j then L_i=1,R_i=N → answer 1, but we already checked that), OR
 - ∃ i≠j: I_i ⊆ I_j, OR
 - ∃ disjoint pair i,j.

Answer = 3 (if not ≤2): check if any 3-op solution exists. Hmm, we need to check feasibility of 3. Given the structure above, the 3-op solution in case 2c is specific, but in general there might be other 3-op solutions. Let's think about how to check 3-op feasibility in general.

3-op solutions: |S| = 3, types assigned. Options:
- 3 type-1: union of 3 intervals = [1,N].
- 2 type-1 + 1 type-2: type-2 op i leaves gap [L_i,R_i] which must be covered by 2 type-1 ops: so [L_i,R_i] ⊆ I_j ∪ I_k.
- 1 type-2 + 2 type-1: same as above.
- 1 type-2 + 2 type-2: 3 type-2 ops: coverage = [1,maxL-1] ∪ [minR+1,N]; need maxL > minR: i.e., ∃ ops with L_a > R_b for some a,b → which is the disjoint condition (∃ two disjoint ops) → but that's already ≤2. So not new.
- 0 type-2 + 3 type-1: covered above.

So the new cases for answer=3: (i) 3 type-1 ops covering [1,N]; (ii) 1 type-2 op i + 2 type-1 ops j,k covering [L_i,R_i] (i.e., [L_i,R_i] ⊆ I_j ∪ I_k).

Hmm, but also we need to double check: is it possible that the answer is 3 but only via these? Yes, these are all cases with exactly 3 ops.

Hmm, this is getting complicated but manageable. But wait — maybe simpler: since the answer ≤ 3 always, and we need to decide 1, 2, or 3 (or -1), let's just write a general feasibility check for k = 1, 2, 3.

Alternatively, we could compute directly:

Let me think about the general structure to check feasibility with ≤ K ops for K ≤ 3:

For K=3: enumerate:
Case A: 3 type-1 ops covering [1,N].
Case B: 1 type-2 (op i) + 2 type-1 (ops j,k) covering [L_i, R_i].

Case A: 3 intervals covering [1,N]: need one with L=1, one with R=N. Then: we need to cover [1,N] with 3 intervals [1,r1], [l2,r2], [l3,N]. Condition: sort... Let's think: we need the union to be [1,N]. With intervals sorted by L: The union covers [1,N] iff (some interval has L=1) and (some has R=N) and the intervals form a connected chain. Simple approach: among the intervals with L=1, take the one with max R (call r_max1). Among intervals with R=N, take the one with min L (call l_minN). Then: check whether the "chain" works: We need to cover [1,N] with 3 intervals. Let's think greedily: candidates for covering [1,N] with at most 3 intervals: 
Let A = max{R_i : L_i = 1} (if none, infeasible). Let B = min{L_j : R_j = N} (if none, infeasible). 
With 3 intervals: we need to cover [1,N]. Options: [1,A] then need to cover [A+1,N] with 2 intervals: need some interval with L ≤ A+1: then from it extend... Simplest: check all combos? With 3 intervals [1,a],[l,N],[x,y]: Hmm. Let's do: the union of 3 intervals = [1,N] iff after sorting by L and merging... Simplest check: For each interval i as the "middle" or... Let's think: 3 intervals covering [1,N]: at least one has L=1, at least one has R=N. Cases: 
 - If ∃ i with L_i=1 and R_i=N → K=1 (already handled).
 - Else: we need intervals [1,r] (L=1), [l,N] (R=N), and possibly a third. The two must satisfy: either r ≥ l-1 (they connect: [1,r]∪[l,N] = [1,N] if l ≤ r+1) → then 2 intervals suffice (but we're in the 3-case, fine), or they don't connect (l > r+1) → then the third interval must bridge: ∃ interval [x,y] with x ≤ r+1 and y ≥ l-1.
 So: condition for ≤3 (and also ≤2 in the first part): ∃ i (L_i=1), j (R_j=N), and possibly k: (R_i ≥ L_j - 1) or (∃k: R_i ≥ L_j - 1... hmm let me redo: need the union [1,N]: the "left" part covered by intervals with L=1... Let's define: p = max{R_i : L_i = 1}, q = min{L_j : R_j = N}. Then [1,p] and [q,N] are covered. If q ≤ p+1 → covered with 2 ops (or 1 if [1,N] exists). Else, need a third interval covering the hole [p+1, q-1]: ∃ k with L_k ≤ p+1 and R_k ≥ q-1.
 That's the check for case A (≤3 intervals of type 1). 

Case B: ∃ i and ops j,k with [L_i,R_i] ⊆ I_j ∪ I_k, j,k ≠ i, j≠k. Hmm. [L_i,R_i] ⊆ I_j ∪ I_k: this means either I_i ⊆ I_j ∪ I_k. Note this could also be handled as: the union of I_j, I_k covers the interval [L_i,R_i]. Cases: if I_i ⊆ I_j → that's the ≤2 case. Otherwise, we need two intervals whose union covers [L_i,R_i]: e.g., one covers [L_i, m] and the other [m+1, R_i] for some m. So: ∃ m: (∃j: L_j ≤ L_i, R_j ≥ m) and (∃k: L_k ≤ m+1, R_k ≥ R_i), with j,k ≠ i.

Hmm. This is getting complicated but let's think about how to check it efficiently. Alternatively, since we know the answer ≤ 3 and the structure (case 2c), maybe we can simplify: if the answer is not ≤2, then we're in case 2c (no containment, no disjoint pair, no [1,N] op) and M ≥ 3, and then the answer is exactly 3 (given the constructive proof: use the second-smallest-L op as type-2 and the smallest-L and third-smallest-L ops as type-1)? Wait, but we need to verify the 3-op solution in that case: gap = [L_2, R_2] (sorted order), covered by O_1 ([L_1,R_1] ⊇ [L_2,R_1]) and O_3 ([L_3,R_3] ⊇ [R_1+1,R_2]). Let me double-check the conditions: sorted by L: L_1 < L_2 < L_3 < ... and R_1 < R_2 < R_3 < .... All contain c: L_i ≤ c ≤ R_i.
- O_1 as type-2: covers [1, L_1-1] ∪ [R_1+1, N].
- O_2 as type-1: covers [L_2,R_2].
- O_3 as type-1: covers [L_3,R_3].
Union: [1,L_1-1] ∪ [L_2,R_2] ∪ [R_1+1,N] ∪ [L_3,R_3]. Since L_2 ≤ c ≤ R_1: [L_2, R_1] ⊆ [L_2,R_2] ✓. So [1,L_1-1] ∪ [L_2, R_1] ∪ [R_1+1,N] ∪ [L_3,R_3]: we have [L_2,R_2] ∪ [R_1+1,N] covers [L_2, N] (since R_1+1 ≤ R_2+1... need R_1+1 ≤ R_2+1 ✓ trivially and the union [L_2,R_2]∪[R_1+1,N] = [L_2,N] if R_1+1 ≤ R_2+1, i.e., R_1 ≤ R_2 ✓). So covered: [1,L_1-1] ∪ [L_2,N]. Missing [L_1, L_2-1]. Now [L_3,R_3]: L_3 ≤ c ≤ R_1 < L_2 → so L_3 < L_2, thus [L_1,L_2-1] ⊆ [L_3, R_3]? Need L_3 ≤ L_1! But L_3 > L_1. Hmm! Mistake.

Let me redo: we need to cover [L_1, L_2 - 1] using O_3 or others. O_3 = [L_3,R_3] with L_3 > L_1. So positions [L_1, L_3-1] are not covered by O_3. Position L_1 needs an op with L ≤ L_1: only O_1 (which is used as type-2). So this doesn't work! Let me redo the analysis.

Hmm. So my earlier claim was wrong. Let's redo: In case 2c (staircase, all contain c), what's the minimal cost? We need position L_1 covered: only O_1 has L = L_1 (all L distinct) → O_1 must be type-1 (covering [L_1,R_1]) OR O_1 as type-2 covers [1,L_1-1] but not L_1 → so if O_1 is type-2, position L_1 must be covered by another op with L ≤ L_1: none. So O_1 must be type-1 (or the answer is -1... unless L_1 = 1, in which case type-2 O_1 covers [1,0] and position 1 needs another op with L ≤ 1 → none → so O_1 must be type 1 anyway... wait if L_1 = 1, then O_1 as type-2 doesn't cover position 1, and no other op has L ≤ 1 → so O_1 must be type 1. Hmm, but if L_1 = 1 and O_1 type-1, then position 1 ✓.)

Similarly position R_M (max R): only O_M has R = R_M → O_M must be type-1 (if O_M is type-2, it covers [R_M+1,N] but not R_M; another op with R ≥ R_M: only O_M itself → so O_M must be type-1).

So O_1 and O_M are type-1, covering [L_1,R_1] and [L_M,R_M]. Since R_1 < R_M and L_1 < L_M: their union = [L_1,R_1] ∪ [L_M,R_M]. For coverage we need R_1 + 1 ≥ L_M, i.e., R_1 ≥ L_M - 1. If R_1 ≥ L_M - 1 then union = [L_1, R_M] which covers [1,N] iff L_1 = 1 and R_M = N. Hmm. So the answer in case 2c: we need more ops to cover the gaps.

So the answer CAN be larger than 3! Let's re-examine. In case 2c: ops sorted, all containing c, no containment (so L distinct and R strictly increasing with L). O_1 and O_M must be type-1. Now, coverage: [L_1,R_1] ∪ ... ∪ [L_M,R_M] must cover [1,N]. Positions 1..L_1-1: need an op with L ≤ ... only type-2 ops cover [1,L_i-1] for i with L_i ≥ 2... A type-2 op O_i covers [1, L_i - 1] ⊇ [1, L_1 - 1] ✓ for any i. So if any op is used as type-2 (and it has L_i ≥ 2... well, coverage [1,L_i-1] which covers position 1 iff L_i ≥ 2), positions 1..L_1-1 are covered.

Hmm, so in case 2c, if L_1 ≥ 2, we need a type-2 op, which covers [1,L_i-1] ∪ [R_i+1,N]. Then position L_1 must be covered by type-1 ops: O_1 covers [L_1,R_1] ✓.

Let's construct a concrete example: N = 100, ops: O_1 = [10, 40], O_2 = [20, 50], O_3 = [30, 60]. Common point: [30,40] ✓. No containment: [10,40] vs [20,50]: not contained ✓. Disjoint? No, all intersect ✓. So case 2c. Now: O_1 must be type-1 (position 10 needs L ≤ 10 → only O_1). O_3 must be type-1 (position 60 needs R ≥ 60 → only O_3). Coverage so far [10,40] ∪ [30,60] = [10,60]. Need 1..9 and 61..100: type-2 ops: any op as type-2 covers [1,L_i-1] ∪ [R_i+1,100]: O_1 → [1,9]∪[41,100]; O_2 → [1,19]∪[51,100]; O_3 → [1,29]∪[61,100]. So we need coverage of [1,9] and [61,100]: a single type-2 op covers both (e.g., O_2: [1,19] ∪ [51,100] ✓). So cost: O_1 type1, O_3 type1, O_2 type2 = 3 ops. Coverage: [10,40]∪[30,60]∪[1,19]∪[51,100] = [1,100] ✓. Cost 3.

Can we do 2? O_1 and O_M must be type-1 → 2 ops = O_1, O_3 type-1: coverage [10,60] ≠ [1,100]. So no. Answer 3 here.

Now let's try to force 4: We need O_1, O_M type-1 (cost 2), plus covering [1,L_1-1] and [R_M+1,N] requires a type-2 op (cost 1) → total 3 + whatever else needed. Let's see: with O_1 and O_M as type-1: coverage [L_1,R_1] ∪ [L_M,R_M]. Suppose there's a "hole" in the middle: [R_1+1, L_M-1] nonempty (i.e., R_1 < L_M - 1). Then we need more type-1 ops to cover the hole, plus a type-2 op for the ends. Hmm! Let's construct: O_1 = [10,20], O_2 = [30,40], O_3 = [50,60], N = 100. But wait, do they all contain a common point? [10,20],[30,40],[50,60] are disjoint! → answer 2 (disjoint pair). Oops. So in case 2c, all ops pairwise intersect, so no holes... Hmm, but the union of O_1..O_M could still have holes? If all pairwise intersect (common point c), then the union contains c. Holes possible? E.g., ops [1,10],[5,15],[12,20]: common point? Need L_max=12 ≤ R_min=10 → no. So all containing c → union contains [maxL, minR] ∋ c but could the union have holes? Ops all contain c: [1,100],[2,3],[4,100]? Do all contain a common point? c must be in [2,3]∩... [1,100] ✓, [2,3] → c ∈{2,3}, [4,100] → no. Hmm. Let's think: if all ops contain c, then the union of ops covers... each op contains c but the union might have holes near c? E.g., ops [1,5],[3,7],[5,9]: common c=5 ✓. Union = [1,9] no holes. Another: [1,3],[2,10],[5,7]: union [1,10] no holes. Hmm, can the union have a hole if all contain c? Suppose union has hole (a,b) with a<b, c ∉ (a,b). WLOG c < a. Then no op intersects (a,b)... but every op contains c < a, and ops are intervals: an op containing c but not (a,b) means R ≤ a. So all ops have R ≤ a... but then minR ≤ a, and c ≤ minR. Hmm, that's fine: all ops ⊆ [1,a]. Then positions in (a,b) are uncoverable → -1. So: if all ops contain c, the union of all ops = [minL, maxR] with no holes? Let's verify: suppose all ops contain c. Take any position p with minL ≤ p ≤ maxR, p ≠ ... Is p covered? Hmm, take p ∈ [minL, maxR]. If p ≤ c: there's an op with L = minL ≤ p ≤ c ≤ its R ✓ covered. If p ≥ c: op with R = maxR ≥ p ≥ c ≥ its L ✓ covered. So yes! The union of all ops = [minL, maxR] — no holes.

OK so in case 2c: all ops contain c, union = [minL, maxR] = [L_1, R_M]. For feasibility we need L_1 = 1 and R_M = N (else positions outside are uncoverable → -1? Not exactly: positions < L_1: need type-2 op with L_i ≥ 2 covering [1, L_i - 1] ⊇ [1, L_1 - 1]? Wait a type-2 op covers [1, L_i-1] which includes position 1 if L_i ≥ 2. So positions [1, L_1 - 1] can be covered by a type-2 op! Because L_1 is the min L; type-2 op with max L covers [1, maxL - 1] ⊇ [1, L_1 -1] as long as maxL > 1, i.e., ∃ op with L ≥ 2. Similarly [R_M+1, N] covered by type-2 op with min R ≤ N-1.

So feasibility in case 2c: L_1 = 1 or ∃ op with L ≥ 2 (the latter is ∃ op with L ≥ 2; if all ops have L = 1 then L_1 = 1 fine); similarly R_M = N or ∃ op with R ≤ N-1. Roughly: if M ≥ 2, then... let's see: we need position 1 covered: ∃ op with L=1 (type1) or ∃ op with L≥2 (type2). If all ops have L=1: but L distinct in case 2c → M=1. So with M≥2 and L distinct: there's an op with L ≥ 2 (since not all can be L=1... well, min L = L_1; if L_1 ≥ 2 then ✓; if L_1 = 1 then some op has L ≥ 2 since M ≥ 2 ✓). So position 1 is always coverable if M ≥ 2. Similarly for N. So case 2c with M ≥ 2 is feasible → answer ∈ {2,3,...}.

Now the cost in case 2c: O_1 must be type-1 (as shown: position L_1 needs an op with L ≤ L_1; only O_1 has L ≤ L_1... wait, if L_1 = 1, then type-2 doesn't cover position 1, so O_1 must be type 1 ✓; if L_1 ≥ 2, then position L_1 could be covered by... ops with L ≤ L_1: only O_1; type-2 covers [L_1-1... no: type-2 O_i covers [1,L_i-1] ∪ [R_i+1,N]; position L_1 covered iff L_1 < L_i or L_1 > R_i, i.e., L_i > L_1 (impossible since L_1 = min L) or R_i < L_1 (possible! if some op has R_i < L_1). Hmm! Right, ops with R_i < L_1: but all ops contain c and L_1 ≤ c... if R_i < L_1 ≤ c ≤ R_i contradiction. So no op has R_i < L_1 ✓ (since R_i ≥ c ≥ L_1). So indeed only O_1 can cover position L_1 → O_1 must be type-1. Similarly O_M must be type-1.

So in case 2c, cost ≥ 2 (O_1, O_M as type-1) and their union = [L_1,R_1]∪[L_M,R_M]. Then we need to cover the rest: [1,L_1-1] ∪ [R_1+1, L_M-1] ∪ [R_M+1,N] (the part not covered). Note [1,L_1-1] and [R_M+1,N] need type-2 ops (type-1 ops all contain c ≥ L_1 > ... hmm, a type-1 op covers [L,R] with L ≥ L_1 → doesn't cover [1,L_1-1]). So we need ≥1 type-2 op (if L_1 ≥ 2 or R_M ≤ N-1, which is the case unless L_1=1 and R_M=N). Hmm, if L_1 = 1 and R_M = N, then [1,N] = union of all ops and we need to cover [R_1+1, L_M-1] with type-1 ops (a type-2 op covers [1,L_i-1]∪[R_i+1,N]; the hole [R_1+1,L_M-1] ⊆ [1,N]... covered by type-2 only if the hole is outside [L_i,R_i], i.e., hole left of L_i or right of R_i; since hole ∋ nothing... hmm, if the hole is a single interval and all ops contain c, then c is in the covered region [1,R_1]∪[L_M,N] → c ≤ R_1 or c ≥ L_M. Since c ≤ R_1 ≤ R_M and c ≥ L_1... hmm.)

OK this is getting complicated but the point is the answer might be > 3. Let's construct an example with a large answer:

Case 2c: ops sorted staircase containing c. O_1, O_M type-1 mandatory. Need a type-2 op to cover the ends. So cost = 2 (O_1,O_M) + 1 (type-2) + extra type-1 ops to cover holes.

Example: N = 100. Ops: O_1 = [1, 30], O_2 = [2, 31], ..., staircase. Let's make: O_1 = [1,10], O_2 = [5,20], O_3 = [8,30], O_4 = [9,99], O_5 = [10,100]? Check staircase: L: 1,5,8,9,10 distinct ✓; R: 10,20,30,99,100 increasing ✓. Common point: [maxL, minR] = [10,10] ✓ (c=10). No containment: [1,10] vs [5,20]: not contained ✓ etc. (R strictly increasing with L ensures no containment ✓). Disjoint pairs: none (all contain 10) ✓.

Now: O_1 = [1,10] must be type-1, O_5 = [10,100] must be type-1. Their union = [1,100] = [1,N] → cost 2! Hmm. Because L_1 = 1 and R_M = N and R_1 = 10 ≥ L_5 - 1 = 9 ✓.

Let's make it harder: O_1 = [5,10], O_2 = [6,20], O_3 = [7,30], O_4 = [8,90], O_5 = [9,95], N=100. Then L_1=5 (so positions 1-4 need type-2 with L ≥ 5... wait, type-2 covers [1,L_i-1] where L_i-1 ≥ 4; to cover positions 1-4 need L_i - 1 ≥ 4 → any op works since all L_i ≥ 5 → [1,L_i-1] ⊇ [1,4] ✓. Similarly positions 96-100 need type-2 with R_i ≤ 95: O_5 has R=95 → [96,100] ✓. And the middle [11,89]: covered by type-1 ops: O_2=[6,20],O_3=[7,30],O_4=[8,90] → O_4 covers [11,89] ✓. So cost: O_1 type1, O_5 type1 (covers [5,10]∪[96,95]... wait O_5=[9,95]: covers [5,10]∪[9,95] = [5,95]), plus O_4 type-1 (covers [8,90]) → total coverage [5,95] — missing [1,4] and [96,100] → need type-2. Hmm: O_1 type-1 [5,10], O_5 type-1 [9,95], O_4 type-1 [8,90] → union [5,95]. Still missing ends. Need a type-2 op: O_2 type-2: covers [1,5]∪[21,100]. Then union: [1,5]∪[21,100]∪[5,10]∪[9,95]∪[8,90] = [1,100] ✓. Cost 5! Hmm, that's using 5 ops. Can we do better? Let's see: minimum: O_1 must be type-1, O_5 must be type-1 (both mandatory as shown). Union [5,95]. Remaining: [1,4] and [96,100] need a type-2 op (cost 1) → and after that, is everything covered? Type-2 op with L_i ≥ 5 covers [1,4] ✓; need R_i ≤ 95 for [96,100]: O_5 (R=95) type-2 would cover [1,8]∪[96,100] ✓ but O_5 is already used as type-1. Hmm! Conflict. So the type-2 op must have L_i ≥ 5 (all have) and R_i ≤ 95 → but the ops are O_1=[5,10] (used), O_2=[6,20] ✓ R=20 ≤ 95 ✓. So use O_2 as type-2: covers [1,5]∪[21,100]. Then coverage: [5,95] (from O_1,O_5) ∪ [1,5] ∪ [21,100] = [1,100] ✓. Cost 3!

Great, cost 3. Let me try to force 4: we need the type-2 op to be constrained. The type-2 op must have R_i ≤ N-1 = 95 and L_i ≥ ... to cover [1,L_1-1] = [1,4] we need L_i ≥ 5 = all ops. So any op works as long as R_i ≤ 95: O_1..O_5 all have R ≤ 95 ✓. So cost 3.

To force 4: we need the mandatory type-1 ops O_1, O_M plus a type-2 op, and then holes in the middle. The middle hole: [R_1+1, L_M - 1] must be covered by additional type-1 ops. Since all ops contain c and c ≤ R_1 or c ≥ L_M... hmm, let's see: c ∈ [maxL, minR]. With the staircase, c ≥ L_M and c ≤ R_1. So c ≤ R_1 and c ≥ L_M → so R_1 ≥ L_M → no middle hole! Because the union [L_1,R_1]∪[L_M,R_M] with R_1 ≥ L_M is contiguous = [L_1,R_M]. Hmm, so in case 2c, O_1 and O_M as type-1 cover [L_1, R_M] (contiguous since R_1 ≥ L_M as both ≥ L_M... wait R_1 ≥ c ≥ L_M ✓). So the union of all ops = [L_1,R_M] contiguous, and O_1 ∪ O_M = [L_1,R_M] exactly. So the remaining holes are [1,L_1-1] and [R_M+1,N] which need type-2 ops (cost 1 suffices? we need a type-2 op covering [1,L_1-1] ∪ [R_M+1,N]: a single op O_i covers [1,L_i-1]∪[R_i+1,N]; we need L_i ≥ L_1 and R_i ≤ R_M: all ops satisfy L_i ≥ L_1 = minL and R_i ≤ R_M = maxR! So ANY op works as type-2 ✓). But the op chosen as type-2 must not be O_1 or O_M. So if M ≥ 3, cost = 3 ✓ (as long as feasible, i.e., L_1 = 1 or ... well, [1,L_1-1] nonempty requires L_1 ≥ 2 to be a problem; if L_1=1 no issue).

Hmm, so if M ≥ 3 in case 2c, cost ≤ 3. And M ≤ 2 in case 2c: no containment, disjoint... M=2: O_1=[L_1,R_1], O_2=[L_2,R_2] with L_1<L_2, R_1<R_2, intersecting. O_1 and O_2 both mandatory type-1 → union [L_1,R_2] must be [1,N] → L_1=1, R_2=N → cost 2. Otherwise -1.

Hmm OK so my earlier analysis (answer ≤ 3) was accidentally right but for the wrong reasons. Let me redo the full case analysis to find the exact answer.

Actually, let's reconsider. I want a clean way to compute the answer ∈ {1,2,3,...} or -1. Since I suspect the answer is ≤ 3 whenever feasible... let me re-derive properly.

Hmm wait, but what about case where there IS containment (sub-case 2a) — then answer ≤ 2 ✓. Disjoint pair → ≤2 ✓. Case 2c → ≤ 3 (M≥3) or ≤2/-1 (M≤2). So answer ≤ 3 always when feasible? Let me double check case 2c more carefully: we need O_1 and O_M as type-1, and one more op as type-2 (any other op, exists since M ≥ 3), giving cost 3. But is the solution valid? Coverage: type-1 O_1 = [L_1,R_1], O_M = [L_M,R_M] → union [L_1,R_M] (contiguous since R_1 ≥ c ≥ L_M). Type-2 op O_i (i ∉ {1,M}): covers [1,L_i-1] ∪ [R_i+1,N]. Since L_i ≥ L_1 → [1,L_i-1] ⊇ [1,L_1-1] ✓ and R_i ≤ R_M → [R_i+1,N] ⊇ [R_M+1,N] ✓. So total coverage = [1,N] ✓. 

But hold on: is it true that O_1 and O_M must be type-1? I showed position L_1 can only be covered by O_1 (type-1) — because: ops with L ≤ L_1: only O_1 (L distinct). Ops with R < L_1: none (all R ≥ c ≥ L_1). So position L_1 is covered only by O_1 used as type-1 ✓. Similarly R_M only by O_M type-1 ✓. So the min in case 2c is exactly 3 (if M ≥ 3) or 2 (if M ≤ 2 and L_1=1,R_M=N) — wait, could it be less than 3 in case 2c? Only 2 (O_1,O_M type-1 covering [L_1,R_M]=[1,N]) → that's the L_1=1,R_M=N case (then answer 2 — but wait, if L_1=1 and R_M=N, then is O_1=[1,R_1] and O_M=[L_M,N]... and we need [1,N] covered: yes cost 2 ✓).

Hmm, but also in case 2c we might have answer 2 via other combos? We showed O_1, O_M both must be type-1, so cost ≥ 2, and if L_1=1, R_M=N and R_1 ≥ L_M - 1 then cost 2 ✓.

OK so now: overall answer = min over cases, but let's just design a direct algorithm:

Since the answer ≤ 3 when feasible, let's compute:
- ans1: is there an op [1,N]? → 1.
- ans2: 2-op solutions: 
  (a) two type-1 ops covering [1,N]: ∃ i,j (i≠j) with union [1,N]: this requires (L_i=1 and R_j=N) and (R_i ≥ L_j - 1) [and similarly symmetric which is implied? Let's think: union of two intervals = [1,N] iff min L = 1, max R = N, and the intervals overlap or are adjacent (no gap). So: ∃ i with L_i=1, ∃ j with R_j=N, and no gap: the two intervals [L_i,R_i],[L_j,R_j]: gap exists iff R_i + 1 < L_j or R_j + 1 < L_i. So need R_i + 1 ≥ L_j and R_j + 1 ≥ L_i. Since L_i=1 ≤ L_j and R_j=N ≥ R_i: R_j+1 ≥ L_i ✓ automatically; need R_i + 1 ≥ L_j.] So condition: ∃ i,j: L_i=1, R_j=N, R_i+1 ≥ L_j. (i and j could be the same only if [1,N] → ans 1 case; but including it is harmless? If i=j then L_i=1,R_i=N → then R_i+1 = N+1 ≥ L_j=N ✓ → condition true → but that's ans 1 which we check first. Fine.)
  (b) type-2 op i + type-1 op j: need [L_i,R_i] ⊆ [L_j,R_j] → I_i ⊆ I_j, i≠j.
  (c) two type-2 ops: disjoint pair.
- ans3: 3-op solutions:
  (A) three type-1 covering [1,N].
  (B) type-2 op i + two type-1 ops j,k covering [L_i,R_i]: i.e., [L_i,R_i] ⊆ I_j ∪ I_k.
  (C) three type-2: equivalent to disjoint pair (covered by ans2).
  (D) type-2 + type-2 + type-1: coverage = [1,maxL-1]∪[minR+1,N] ∪ I_k ⊇ [1,N] iff the gap [maxL,minR] ⊆ I_k → that's a subcase of (B) with 1 type-1? Actually (B) with 2 type-1 is a superset... hmm, (D) has 1 type-1 + 2 type-2 = 3 ops: gap = [max L over the two type-2, min R] ⊆ I_k. Since the gap with 2 type-2 ops ⊆ gap with 1 type-2 op... hmm, if we use i,j as type-2 and k as type-1 with gap ⊆ I_k, then also using just i as type-2: gap [L_i,R_i] ⊇ [gap_ij], so [L_i,R_i] ⊆ I_k ∪ (coverage of j) — but j is type-2. Hmm, so (D) is not exactly a subcase of (B). But note: in (D), we could consider the alternative: use k as type-2 and i or j as type-1? Let's see: coverage of (D): [1,maxL-1] ∪ [minR+1,N] ∪ I_k = [1,N] means the intersection region G = [maxL, minR] ⊆ I_k. Alternative 2-op solution: use k as type-2? Then coverage [1,L_k-1]∪[R_k+1,N] and we'd need G ⊆ that... Hmm. Alternatively: since G ⊆ I_k, and we have 3 ops i,j,k: is there a 2-op solution? Consider using i as type-2 and k as type-1: coverage [1,L_i-1]∪[R_i+1,N]∪[L_k,R_k]. For this to be [1,N] we need [L_i,R_i] ⊆ [L_k,R_k] (containment). Hmm, not guaranteed.
  
  Let's not over-think: (D) case: gap [max(L_i,L_j), min(R_i,R_j)] ⊆ I_k. Since max(L_i,L_j) ≥ L_i and min(R_i,R_j) ≤ R_i, G ⊆ I_i ∩ I_j... anyway. Let's just handle it: (D) means: ∃ i,j,k distinct with [max(L_i,L_j), min(R_i,R_j)] ⊆ [L_k,R_k]. Hmm. Note this implies I_i ∩ I_j ⊆ I_k. And with the two type-2 ops, coverage outside G is complete. So total = [1,N] ✓.

Hmm, is (D) ever strictly better than (A),(B),(C)? Let's think: (D) has cost 3. If (D) is feasible, is (B) or (C) or (A) also feasible? (D): G = I_i ∩ I_j ⊆ I_k. If I_i ∩ I_j = ∅ → (C) gives 2. Else I_i ∩ I_j ≠ ∅, and G ⊆ I_k. Now consider (B): ∃ op i (as type-2) + 2 type-1 covering [L_i,R_i]: we need [L_i,R_i] ⊆ I_p ∪ I_q. We have I_k ⊇ G = I_i ∩ I_j. Hmm, [L_i,R_i] ⊋ G possibly. Hmm.

Let's think about whether we can restrict to simpler checks. Alternatively, let's do a more systematic approach:

Since answer ≤ 3, let's do a direct search over all "3-op" configurations smartly? Hmm, M^3 is too much.

Alternative plan: Compute the answer using the structural characterization derived above:

Let's define the problem cleanly and find the exact min cost via a case analysis. Let me think about the following general approach:

The answer = min over:
1. min # of type-1 ops to cover [1,N] (call this c1) — could be large, but we only care whether it's ≤ 3.
2. min over type-2 op i of (1 + min # type-1 ops to cover [L_i,R_i], excluding i) — again only care if ≤ 3 (i.e., ≤ 2 type-1 ops).
3. min over pairs as type-2 of (2 + min # type-1 covering the intersection).

Given the answer ≤ 3, we need to check all configurations with ≤ 3 ops. Let's enumerate the configurations with cost ≤ 3:
- 1 type-1 op: covers [1,N] → op = [1,N].
- 1 type-2 op: covers [1,N]? Never.
- 2 type-1: union [1,N].
- 1 type-1 + 1 type-2: I_type2 ⊆ I_type1.
- 2 type-2: disjoint pair.
- 3 type-1: union [1,N].
- 2 type-1 + 1 type-2: [L_i,R_i] ⊆ I_j ∪ I_k.
- 1 type-1 + 2 type-2: I_i ∩ I_j ⊆ I_k (gap of the two type-2 ops ⊆ the type-1 op).
- 3 type-2: disjoint pair (subset of 2 type-2 case).

So we need to check these conditions. Let's figure out efficient checks for each:

(1) ∃ op with L=1,R=N → ans 1.
(2a) 2 type-1: ∃ i,j: L_i=1, R_j=N, R_i ≥ L_j - 1. [Note: this also covers the case where 2 ops with L=1... general condition: min L = 1, max R = N, no gap between the two chosen. Precisely: ∃ i,j with L_i = 1, R_j = N, and R_i + 1 ≥ L_j.]
   Hmm wait, is that right? Union of [L_i,R_i] and [L_j,R_j] = [1,N]. Need min(L_i,L_j)=1 → say L_i = 1. Need max(R_i,R_j) = N → say R_j = N. Need union connected: the union covers [1,R_i] ∪ [L_j,N]; connected iff L_j ≤ R_i + 1. ✓. So condition as stated.
(2b) ∃ i≠j: I_i ⊆ I_j.
(2c) ∃ disjoint pair.
(3A) 3 type-1 covering [1,N]: Let p = max{R_i : L_i = 1} (or -inf if none), q = min{L_j : R_j = N} (or +inf). Then [1,p] ∪ [q,N] covered by 2 ops. If q ≤ p+1 → 2 ops suffice (already counted). Else, need a third op to cover [p+1,q-1]: ∃k: L_k ≤ p+1 and R_k ≥ q-1. So condition: (p exists and q exists) and (q ≤ p+1 or ∃k with L_k ≤ p+1, R_k ≥ q-1).
   Hmm, careful: is it optimal to use the op with L=1 and max R, and the op with R=N and min L? For covering [1,N] with 3 intervals: the first interval must have L=1 (to cover position 1) — take the one with max R = p ✓ (best). The last must have R=N — take min L = q ✓. Then the third must cover [p+1, q-1] — any op with L_k ≤ p+1 and R_k ≥ q-1. Yes, this is optimal (exchange argument).
   Hmm, but one subtlety: the op with L=1 and max R might be the same as the op with R=N and min L. Then we'd have only 2 distinct ops — but then that single op has L=1 and R=N → ans 1 case. So fine.
(3B) ∃ i, and j≠k≠i with [L_i,R_i] ⊆ I_j ∪ I_k. Condition: ∃ i,j,k distinct: I_i ⊆ I_j ∪ I_k.
   How to check efficiently? I_i ⊆ I_j ∪ I_k means: [L_i,R_i] ⊆ union. The union of two intervals covers [L_i,R_i] iff: either (I_j ∪ I_k covers it as a connected interval containing [L_i,R_i]) or (the union is disconnected but both ends covered — impossible for an interval: if disconnected, the union has a hole, and [L_i,R_i] is an interval, so [L_i,R_i] must lie within one component → then it's covered by one op → the containment case 2b with the third op... hmm, careful: if [L_i,R_i] ⊆ I_j alone then that's the 2b case (cost 2). So for cost exactly 3 we might have [L_i,R_i] ⊆ I_j ∪ I_k with both needed.)
   Condition for [L_i,R_i] ⊆ I_j ∪ I_k: Let's think: define for the pair (j,k): the covered set. We need L_i ≥ min(L_j,L_k)... hmm, more carefully: [L_i,R_i] ⊆ I_j ∪ I_k iff for every p ∈ [L_i,R_i], p ∈ I_j or p ∈ I_k. 
   A cleaner way: [L_i,R_i] ⊆ I_j ∪ I_k iff (L_i ≥ min(L_j, L_k)) and (R_i ≤ max(R_j,R_k)) and (the "gap" between I_j and I_k, if any, doesn't intersect [L_i,R_i]) — i.e., if L_j > R_k + 1 or L_k > R_j + 1 (disjoint), then [L_i,R_i] must avoid the gap (L_k, ... ) hmm, but since [L_i,R_i] is an interval and the gap is a hole, [L_i,R_i] must be inside one of the components → but then it's covered by a single op, which means the 2b case. Hmm, no: [L_i,R_i] inside one component means [L_i,R_i] ⊆ I_j → containment → cost 2. So for the "new" 3-cost case, we need I_j, I_k to intersect (or be adjacent) and their union to be a connected interval covering [L_i,R_i]: condition: min(L_j,L_k) ≤ L_i, max(R_j,R_k) ≥ R_i, and I_j ∩ I_k ≠ ∅ (i.e., max(L_j,L_k) ≤ min(R_j,R_k)). Actually if they're adjacent (L_k = R_j + 1), the union is [min L, max R] contiguous → covers [L_i,R_i] iff minL ≤ L_i and maxR ≥ R_i. So condition: the union is contiguous (max(L_j,L_k) ≤ min(R_j,R_k) + 1) and min(L_j,L_k) ≤ L_i and max(R_j,R_k) ≥ R_i.
   So: ∃ j,k: (union contiguous) and (min L ≤ L_i) and (max R ≥ R_i) and j,k ≠ i.
   To check efficiently: sort by L. For each i, we need to find j,k (≠ i) with min(L_j,L_k) ≤ L_i, max(R_j,R_k) ≥ R_i, contiguous union.
   Hmm. Simplify: it suffices to consider: one op with L ≤ L_i (covering the left part) and one op with R ≥ R_i (covering the right part), and they must connect: i.e., ∃ j with L_j ≤ L_i and R_j ≥ (something), ∃ k with R_k ≥ R_i and L_k ≤ R_j + 1. Hmm. Let's think: we want to cover [L_i,R_i] with 2 intervals. Greedy: first pick the interval with L ≤ L_i and max R (call r1); if r1 ≥ R_i done with 1 (2b case); else pick an interval with L ≤ r1+1 and max R; need ≥ R_i.
   So for each i, the check is: does the greedy covering of [L_i,R_i] with 2 intervals succeed (using ops ≠ i)? O(M) per i with preprocessing? Let's think: define best[p] = max{R_j : L_j ≤ p} (prefix max over sorted ops). Then greedy for [a,b]: cur = a; pick r1 = best[a] (excluding op i — careful); if r1 ≥ b: 1 op; else cur = r1+1; r2 = best[cur] (excluding i); if r2 ≥ b: 2 ops.
   The exclusion of op i complicates but we can handle: best[a] excluding op i = max(prefix max, ...) hmm, we need the max R among ops with L ≤ a, excluding op i. If the prefix max is achieved by an op other than i, fine; else use the second best. We can precompute the top-2 R values for prefix maxima. Since only op i is excluded per query, we can precompute prefix top-2.
   But careful: in the greedy, both steps must exclude i, and also the two chosen ops must be distinct (they will be, since the greedy picks strictly increasing R... hmm, the same op could be picked twice? If r1 = best[a] and then cur = r1+1, best[cur] might be the same op (if its L ≤ cur too) — then it's the same op picked twice, which is invalid but also means r2 = r1 < b... Actually if best[cur] = same op then r2 = r1 < b → fails anyway. Hmm, but the exclusion matters: we might need to exclude the op picked in step 1 too? No — in the greedy for 2 ops we pick op1 for step 1 and op2 for step 2; they must be different ops. If best[cur] refers to op1 again, then r2 = R_1 = r1 < b so it fails, but maybe another op would give a larger R... no, best[cur] ≥ best[a] includes op1's R; if best[cur] = R_1 (op1 has the max R among L ≤ cur), then no other op has R > R_1, so no alternative. But could another op have R = R_1? Doesn't matter, we need R ≥ b > r1 = R_1. So failing is correct. OK.
   So: for each i, do a greedy check with 2 steps, excluding i, using prefix-top-2 structure. That's O(M log M) or O(M) with sorting. 

Hmm, but wait. We should be careful: the greedy "cover [a,b] with ≤2 intervals excluding op i" is a valid check for (3B) — but we also need the ops j,k ≠ i. The greedy with top-2 handles that.

(3D) ∃ i,j,k distinct: I_i ∩ I_j ⊆ I_k. Hmm. This is the "1 type-1 + 2 type-2" case. Let's think about how to check this efficiently, or determine if it's ever needed.

Hmm, note that (3D) with I_i ∩ I_j = ∅ → 2-op solution (2c) exists → answer 2. So assume I_i ∩ I_j ≠ ∅ and G = I_i ∩ I_j ⊆ I_k. 

Is (3D) ever strictly better than the others? Let's think... Suppose (3D) is feasible but (3B) is not. Hmm. Let's think about the case analysis result: answer ≤ 3 always. So if the answer is 3, some configuration works. But for the algorithm, I need to check all configurations to decide if the answer is 2 or 3 (or -1). So I need to check (3A), (3B), (3D) [and (3C) = 2c].

Alternatively, use the structural analysis: the answer is -1, 1, 2, or 3, and we can characterize when it's ≤2 (cases 1,2a,2b,2c) and otherwise, if feasible, the answer is 3. And feasibility can be checked... but feasibility check might be complex. Hmm. But we know: answer ≤ 3 iff feasible. So: if not ≤ 2, then check feasibility; if feasible → answer 3, else -1.

But we'd need a clean feasibility check. Alternatively check (3A), (3B), (3D) directly. Let's think about (3D) more.

(3D): ∃ distinct i,j,k with I_i ∩ I_j ⊆ I_k.

Hmm. Let's think about when this can happen but (3B) can't. 

Actually, let's reconsider: maybe simplify by noting the structural result: answer ≤ 3 iff feasible, and moreover, the structure tells us: if there's no containment (I_i ⊆ I_j for i≠j) and no disjoint pair, then all ops pairwise intersect → common point c → and O_1 (min L), O_M (max R) must be type-1, and any third op as type-2 works → cost ≤ 3 (if M ≥ 3). If M ≤ 2 → cost 2 iff [1,N] = union.

So algorithm:
- Check ans 1: ∃ op [1,N] → print 1.
- Check ans 2 via: (2a) two type-1 covering [1,N]; (2b) containment pair; (2c) disjoint pair. If yes → print 2 with the corresponding ops.
- Else: check if the "case 2c" structure applies: no containment, no disjoint pair, M ≥ 3 → then answer 3: assign O_1 (min L) type 1, O_M (max R) type 1, and another op (e.g., O_2 or the one with max L... need L_i ≥ L_1 ✓ any and R_i ≤ R_M ✓ any) type 2, rest type 0. Wait, but we need to double check the validity: we need coverage = [1,N]. As shown: type-1 O_1 ∪ O_M = [L_1, R_M] (contiguous since R_1 ≥ c ≥ L_M). Type-2 op with L_i ≥ L_1 (any) covers [1,L_i-1] ⊇ [1,L_1-1] ✓, and R_i ≤ R_M (any) covers [R_i+1,N] ⊇ [R_M+1,N] ✓. So coverage = [1,N] ✓
</thinking>

