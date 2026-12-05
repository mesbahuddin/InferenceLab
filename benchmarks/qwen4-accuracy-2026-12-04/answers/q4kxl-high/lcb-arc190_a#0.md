<thinking>
We need to solve this problem: minimize the number of operations with cost 1 (operations 1 and 2), where each operation 1 sets [L,R] to 1, each operation 2 sets complement to 1. Final: all ones. Minimize number of chosen operations (cost-1 ops), others do nothing.

Classic approach: Let's think. Suppose we choose a set S of operations, each is type 1 or 2. The condition for all ones: For each position j, there must be some chosen op that covers j with a 1.

A type-1 op at (L,R) covers [L,R]. A type-2 op at (L,R) covers [1,L-1] ∪ [R+1,N].

We want to minimize |S|. Known solution: The answer is at least... Let's think.

Standard solution (this is AtCoder ABC ... "Make It 1"? Actually it's ABC 236 or similar... Let me recall: This is AtCoder ABC 226? Hmm. Let me think: "There is an integer sequence x ... operation 0/1/2" — This is ABC 231? Let me just solve.

Approach: The final answer is either 1 or 2 typically? No, could be more? Let's think: If we use only type-1 ops, the union must cover [1,N]. If we use only type-2 ops, then the uncovered parts... each type-2 op covers complement of interval; union of complements must be [1,N], i.e., intersection of intervals must be empty. If we mix, we can do combos.

Hmm, minimum cost could be more than 2? Let's think: With type-1 ops, cover [1,N] using given intervals. With a mixture... Actually the minimal could be large? Let's think: Suppose we use a set of type-1 ops with union covering [1,N] — minimal number is like interval covering (greedy). Could be large (e.g., M intervals each of length 1 needed... e.g., N=1000000 with intervals covering, minimal cover could be up to M). So yes, minimum can be large.

Hmm, but combining type-2 ops complicates. Let me think about the structure.

Let me denote chosen set S. Positions not covered by any type-1 chosen op must be covered by type-2 chosen ops. A position j is covered by type-2 op (L,R) iff j < L or j > R.

Let U = union of intervals of chosen type-1 ops. The uncovered positions V = [1,N] \ U must be covered: for each j in V, some chosen type-2 op (L,R) with j<L or j>R, i.e., interval [L,R] doesn't contain j.

If we choose k type-2 ops with intervals I_1..I_k, then a position j is NOT covered iff j is in all I_1..I_k, i.e., j ∈ ∩ I_t. So V must be disjoint from the intersection of the chosen type-2 intervals. If k=0, then V must be empty. If k>=1, intersection could be empty (then fine).

So the problem: minimize (number of type-1) + (number of type-2) such that either:
- Case A: no type-2 ops, and union of chosen type-1 intervals = [1,N]. Minimize count.
- Case B: at least one type-2 op, and let T = intersection of chosen type-2 intervals; need T ∩ V = ∅ where V = [1,N] minus union of chosen type-1 intervals. Hmm, but T depends on which type-2 ops chosen.

Wait but careful: positions in V are uncovered by type-1 ops; they need coverage from type-2 ops. So need: for all j in V, j ∉ some intersection... Actually we need for each j in V, exists type-2 chosen op not containing j. Equivalently, j ∉ ∩_{chosen type-2 ops} I_t. So V ∩ ∩ I_t = ∅.

Hmm. So if we pick one type-2 op with interval [L,R], then we need V ∩ [L,R] = ∅, i.e., V ⊆ [1,L-1] ∪ [R+1,N].

So the total minimum: we want to minimize a + b where a = min type-1 ops to achieve union U with the property, b = number of type-2 ops.

Observation: Typically b ∈ {0, 1, 2}? Hmm, is b ≤ 2 always sufficient if any b works? Let's think: if we have a solution with type-2 ops, the intersection of all chosen type-2 intervals T. We need T disjoint from V. Hmm.

Alternative known solution: This is AtCoder ABC 258 F? Hmm. Let me recall: I think this is ABC 249? Let me think of the intended solution.

Actually, I recall this problem: AtCoder Beginner Contest 261 ... no. Let's think: "x = (0,...,0)", "operation 2: set x_j = 1 if L_i <= j <= R_i does not hold" — I believe it's ABC 251 E? Hmm.

Let me just design an algorithm.

Key insight: The answer is small in terms of structure. Let's think about the possible minimum values.

Claim: The optimal solution uses either:
- Only type-1 ops (case A), needing to cover [1,N] by union of intervals.
- Or type-1 ops plus at least one type-2 op.

Now, consider case B. Suppose we pick a type-2 op with interval [L,R]. The uncovered-by-type-1 positions V must avoid [L,R] entirely... wait no: V ∩ [L,R] = ∅ means all positions in [L,R] are covered by type-1 ops (union U ⊇ [L,R]), and positions outside [L,R] can be uncovered.

Hmm, that's the condition with a single type-2 op: U must cover [L,R], i.e., we need to cover the interval [L,R] with type-1 ops (positions within [L,R]). Then positions outside are automatically handled by the type-2 op. Wait: V = complement of U. Condition V ∩ [L,R] = ∅ ⟺ [L,R] ⊆ U. Yes! So with a single type-2 op (L,R), we need chosen type-1 ops to cover exactly the interval [L,R] (well, cover [L,R], possibly more).

So: cost = 1 + (min number of type-1 intervals needed to cover [L_i, R_i]).

With multiple type-2 ops, the intersection of their intervals... Using two type-2 ops with intervals I_1, I_2 gives intersection I_1 ∩ I_2, which is smaller, so we need to cover I_1 ∩ I_2 with type-1 ops. But with 2 ops, intersection is a sub-interval of each. Hmm, but is 2 type-2 ops ever better than 1? With 2 type-2 ops, we pay 2 + cover cost of intersection, vs 1 + cover cost of a single interval which is ⊇ intersection. Since covering a smaller interval costs at least as much... Actually min cover cost for a smaller interval ≤ cost for larger interval. So 1 type-2 op with interval J: cost 1 + c(J) where J ⊇ I_1∩I_2 implies c(J) ≤ c(I_1∩I_2). So 2 type-2 ops is never better than using just the single best type-2 op? Wait but the constraint is different: with 2 type-2 ops, we need to cover I_1 ∩ I_2 only. With 1 type-2 op we need to cover I_1 (or I_2), which is larger or equal. Since we can choose the single type-2 op to be whichever... hmm, using only I_1: cost 1 + c(I_1) vs 2 + c(I_1∩I_2). Since c(I_1∩I_2) ≤ c(I_1), we get 1 + c(I_1) ≥ 1 + c(I_1∩I_2), and 2 + c(I_1∩I_2) ≥ 1 + c(I_1∩I_2). So it's not immediately comparable. Hmm: could 2 type-2 ops beat 1? Consider: we need to cover I_1 ∩ I_2 which might be much cheaper than covering I_1 alone. Then cost 2 + c(I1∩I2) vs 1 + c(I_1). If c(I_1) is huge and c(I1∩I2) small, then 2 + small could be < 1 + huge. So yes, multiple type-2 ops could help.

Hmm, this becomes complex. Let's think more cleverly.

Let me reconsider. General formulation: choose set S. Let's define: positions covered by type-1 ops U, and uncovered V must satisfy V ∩ T = ∅ where T = ∩ of type-2 intervals (or T = [1,N] if no type-2 ops... wait if no type-2 ops, then V must be empty since uncovered positions have no coverage).

Hmm right. Let's think about the structure of the answer. I recall this is AtCoder ABC "Pre-exclusion"? Hmm.

Let me search memory: This looks like AtCoder ABC 273 or ABC 274... Actually I think it's ABC 279 F? Hmm no.

Let's think from scratch and find the intended solution.

Think of it as: we want to minimize number of chosen ops. The answer K. Let's think about small K.

Case K = 0: impossible unless... x must be all 1 initially, but N ≥ 1 so impossible. Actually with 0 ops, x is all zeros, so not achievable. So K ≥ 1.

Hmm, let's think about what the minimum is. Let's think in terms of: we want to choose, for each i, op_i ∈ {0,1,2}. Constraint: for every position j ∈ [1,N], ∃ i with (op_i = 1 and L_i ≤ j ≤ R_i) or (op_i = 2 and not(L_i ≤ j ≤ R_i)).

Minimize number of i with op_i ≠ 0.

Equivalently: for each position j, define the set of "good" ops for j: G_j = {i : op 1 covers j} ∪ {i : op 2 doesn't cover j}. We need each j to have at least one chosen op from G_j. Minimize |chosen| hitting all G_j... this is a hitting set problem but with special structure.

Let's think: op 1 for i is good for j iff L_i ≤ j ≤ R_i. Op 2 for i is good for j iff j < L_i or j > R_i.

Hmm. Let's think of it differently: think of each op i as being able to "cover" the set C_i ⊆ [N]. We need a set cover of size min... but structure gives polynomial.

Alternative approach: think about the answer's possible values. I suspect the answer is at most ~ small, or the structure is: answer = min over "patterns".

Let me consider: The chosen set S. Type-1 ops chosen: A ⊆ S, type-2: B ⊆ S. Union of A's intervals must contain [N] \ T where T = ∩_{B} I. Hmm.

Let's think about it as: minimize |A| + |B|.

Let's define f(U) = min number of type-1 intervals needed to cover set U (union of intervals, U must be covered). Hmm.

Alternative idea: think about the "gaps". Let's consider the answer possibilities:

Since we can consider: maybe optimal solution has |B| ≤ 2? Let's test with the reasoning: Suppose optimal has |B| = b ≥ 1 with type-2 intervals I_1,...,I_b, intersection T = ∩ I_t. Then A covers [N]\T, and cost = |A| + b.

Hmm, consider using b type-2 ops; T = ∩ I_t. Let T = [l, r] (could be empty). Then A must cover [1,l-1] ∪ [r+1,N] — two intervals. And |A| ≥ min cover of those two pieces.

Alternatively use single type-2 op = I_t for the t giving smallest T' = I_t ⊇ T; then A must cover [N] \ I_t. Hmm.

I think there might be a cleaner way to think about this problem. Let me look at the samples.

Sample 3: N=5, intervals [1,3], [2,5]. Answer 2 with ops "1 1": op1 sets [1,3] = 1; op2 sets [2,5] = 1; union = [1,5]. Yes cost 2. Could cost 1? Op 1 with [1,3] leaves 4,5 uncovered. Op 2 with [1,3] covers 4,5 leaves 1,2,3 uncovered. Op1 [2,5] leaves 1. Op2 [2,5] covers 1. So no. Answer 2.

Sample 4: intervals [1,3],[2,4]. Answer -1. Because to cover position... Let's check: can we ever achieve? With both ops type 1: union [1,4], missing 5. With op1=1, op2=2: covered = [1,3] ∪ {1} = [1,3], missing 4,5. op1=2, op2=1: {4,5} ∪ [2,4] = [2,5], missing 1. op1=2,op2=2: {4,5} ∪ {1} missing 2,3. So -1.

So there are infeasible cases.

Let me think about the general structure more carefully.

Let's think about which positions are "hard". Consider position 1 and position N as special maybe.

Hmm, let me think about the problem as a 2-SAT / covering problem with monotone structure.

Alternative: think about the problem as: we need to choose ops such that all positions covered. Let's think about the complement: For a chosen set S to fail, there's a position j uncovered.

Hmm, think about the structure: Let's consider that the answer K. Claim: the optimal K satisfies... Hmm.

Let me think about a different angle. Suppose we decide the set B of type-2 ops with nonempty intersection T = [l,r] (if empty intersection, then all positions outside are covered by type-2 ops, and type-1 ops must cover nothing... wait no: if T is empty, then every position is outside at least one of the type-2 intervals, so all positions covered by type-2 ops! Then B alone covers everything: cost = |B|. Nice, that's a special case: if there exist type-2 ops whose intervals have empty common intersection, then those alone suffice.

So: sub-problem B': find minimum number of intervals (from the given ones) with empty intersection. Minimum such number is at most 2 (if two intervals are disjoint, done). So B' ∈ {0 (if no interval is empty... all intervals are nonempty since L ≤ R, so a single interval never has empty intersection), 1 impossible, 2: if exists pair with disjoint intervals}. Wait: single interval [L,R] is nonempty, so b=1 can't cover everything alone. b=2: two disjoint intervals I_1 ∩ I_2 = ∅ means R_1 < L_2 or R_2 < L_1. So if there exist two ops with disjoint intervals, answer ≤ 2. But maybe the answer is 1 via a type-1 op with [L,R] = [1,N].

Hmm OK so the answer could be 2 in many cases. But when intervals pairwise intersect (Helly property in 1D: pairwise intersecting intervals have common point), then... if all intervals pairwise intersect, they have a common point (Helly in 1D for intervals). Then any set of type-2 ops has nonempty intersection T containing that common point. So T ≠ ∅ always.

Hmm, so let's structure:

Let P = set of points contained in all intervals? Let's define the common intersection of ALL intervals: T_all = [max L_i, min R_i]. If all intervals have a common point c, then any subset of type-2 ops has intersection containing c... wait, intersection of a subset ⊇ intersection of all. So c is in all intersections. So T always contains c (if we use ≥1 type-2 ops, or with 0 type-2 ops T is defined as everything uncovered must be empty).

OK let's think about the general algorithm.

Full formulation: minimize |A| + |B| where A = set of type-1 ops chosen, B = set of type-2 ops chosen, subject to: [1,N] ⊆ U(A) ∪ (complement-of-union-coverage)... let me redo:

Position j covered ⟺ (j ∈ U(A)) or (∃ i ∈ B with j ∉ I_i) ⟺ (j ∈ U(A)) or (j ∉ T) where T = ∩_{i∈B} I_i (T = [1,N] if B empty... no wait, if B is empty then the condition "∃ i ∈ B" is false, so j covered iff j ∈ U(A)).

So condition: [1,N] ⊆ U(A) ∪ ([1,N] \ T) = U(A) ∪ (complement of T). So we need T \ U(A) = ∅, i.e., T ⊆ U(A), when B ≠ ∅; and when B = ∅, need U(A) = [1,N].

Note when B = ∅, "T ⊆ U(A)" would be vacuous, but we need U(A) = [1,N]. So the B=∅ case is: cover everything with type-1.

Case B ≠ ∅: need T = ∩_{i ∈ B} I_i ⊆ U(A).

So we want to minimize |A| + |B|.

Let's define for an interval [l, r] (or a union), g([l,r]) = min number of type-1 intervals to cover [l,r]. Note we need to cover exactly the interval T (or a superset—covering T means covering T's positions).

So: total = min over nonempty B of (|B| + g(∩_{i∈B} I_i)), and also compare with g([1,N]) (type-1 only).

Now, T = intersection of a subset of intervals = [max of L's, min of R's] over the subset. So T is determined by choosing a sub-multiset; T is any interval [l, r] where l = L_{i1}, r = R_{i2} for some i1, i2 ∈ B, with l ≤ r, and the intersection taken over the subset.

To minimize |B| + g(T): note that g is monotone: T' ⊆ T ⟹ g(T') ≤ g(T). So for a fixed choice of a subset B, taking T = ∩ B, we want... we want small |B| and small g(T). For a given pair (i1, i2) ∈ B², T ⊆ I_{i1} ∩ I_{i2}, so g(T) ≤ g(I_{i1} ∩ I_{i2}). So best would be |B| = 2 with T = I_{i1} ∩ I_{i2}: cost 2 + g(I_{i1} ∩ I_{i2}). But maybe |B|=1 with T = I_{i}: cost 1 + g(I_i). Or larger B with smaller T: |B| = b, cost b + g(T) where T is an intersection of b intervals.

Hmm, but can |B| > 2 be useful? Let's see: For |B| = 2 with intervals I_1, I_2 giving T_{12} = I_1∩I_2. For |B| = 3, T_{123} = T_{12} ∩ I_3 ⊆ T_{12}. Cost 3 + g(T_123) vs 2 + g(T_12). If g(T_123) << g(T_12), could be better. E.g., g(T_12) = 100, g(T_123) = 0? g = 0 means T empty... if T = ∅ then cost 2 + 0 = 2 using B={1,2,3}? But if T_123 = ∅, then also... hmm, T_12 ∩ I_3 = ∅ but T_12 ≠ ∅. Then cost with B = {1,2,3} is 3 + 0 = 3. Hmm wait |B| = 3, so cost is 3, not 2.

Right, cost = |B| + g(T). So larger |B| costs more. Hmm.

So essentially we want to find min over subsets. Note that adding more intervals only shrinks T. Let's think: is it ever beneficial to use 3 or more type-2 ops? Suppose optimal B with |B| = b ≥ 3 and T = ∩ B. Then consider... hmm, hard to say in general. But there's a natural bound: the answer is at most... hmm.

Let's think about upper bound on the answer. Hmm, in general the answer could be large: e.g., N = 10^6, M = 2*10^5 intervals each [k, k+... ] small intervals covering [1,N] with type-1 ops: then to cover [1,N] with type-1 ops might need many. E.g., intervals [1,1],[2,2],...,[N,N] but M ≤ 2*10^5 < N = 10^6, then infeasible. Hmm. With M = 2*10^5 and N = 2*10^5, we could have all singletons: then type-1 needs 2*10^5 ops, or type-2 ops: any two singletons are disjoint → 2 ops. So answer 2.

Let's think about when the answer is large. Hmm, hard to construct. Let's think: intervals pairwise intersecting means common point. If all intervals share a common point c... Consider using type-2 ops: all of them contain c, so c is never covered by type-2 ops. So we need type-1 ops to cover c. Similarly, other positions...

Hmm, let's think about the problem from the perspective of the known editorial. Let me think about which contest: This is ABC 251? Let me think... "Operation 2: For each integer j, if L_i ≤ j ≤ R_i does not hold, set x_j = 1" — I'm fairly confident this is AtCoder ABC 236 Ex? No...

Hmm, maybe it's from ABC 261 G? Let's just solve it.

Let me think about the structure more concretely with the covering view.

Let's denote the intervals I_i = [L_i, R_i].

Total cost = min over:
(a) min # type-1 intervals covering [1,N]  [B empty]
(b) min over nonempty B: |B| + g(∩_{i∈B} I_i).

Now for (b): note that if ∩ B = ∅, cost = |B|, and minimum such |B| is 2 (two disjoint intervals) — actually could be 1 if... no, single interval nonempty. So if there exist two disjoint intervals, cost (b) ≤ 2, and since cost 1 requires a single op covering everything (type-1 with [1,N], or type-2 with... type-2 op covers everything only if the interval is empty, impossible) — hmm cost 1: single type-2 op with [L,R] = ∅ impossible; single type-1 with [L,R]=[1,N]. So:

If some interval is [1,N]: answer 1.
Else if two intervals are disjoint: answer 2? Well need to double check answer isn't 1 in other ways — cost 1 means only one op is non-zero: either type-1 [1,N] or type-2 covering all (needs L>R, impossible). So yes, if not [1,N]-interval and two disjoint intervals exist, answer is exactly 2.

Otherwise, all intervals pairwise intersect ⟹ all intervals share a common point c = [max L, min R] nonempty.

Hmm, then for any nonempty B, T = ∩B ⊇ I_common... T ⊆ each I_i. And g(T) ≥ ... hmm.

OK so in the pairwise-intersecting case, we need to compute min over b ≥ 1 of (b + g(T_b)) where T ranges over intersections of subsets. Plus case (a).

Hmm, this is getting complicated. Let me think about it as: we want min over subsets S of ops of (number of type-2 in S + number needed type-1 to cover T_S).

Alternatively, think of the "dual": Let's think of which type-1 ops we use. Hmm.

Let me think about the problem from the perspective of the known editorial. Let me think about which contest: This is ABC 251? Let me think...

Let me think about the structure of g. g(J) = min number of given intervals to cover interval J. That's a standard greedy.

Hmm, maybe there's a simpler characterization. Let's think again.

Alternative viewpoint: Let's think about the final answer K. We choose ops. Let's think about "which ops are type 2" — maybe think of it as: at most 2 type-2 ops needed? Let's test: is |B| = 3 ever strictly better?

Suppose optimal B with |B| = 3, T = I_1 ∩ I_2 ∩ I_3, cost 3 + g(T). Compare with using B = {1,2}: cost 2 + g(I_1∩I_2). We have T ⊆ I_1∩I_2 so g(T) ≤ g(I_1∩I_2). So 3 + g(T) vs 2 + g(T_{12}). Better iff g(T) + 1 < g(T_{12}), i.e., g(T_{12}) - g(T) > 1. Possible? g(T_{12}) could be large while g(T) is small. Example: T_{12} = [1, 100] requiring many intervals to cover, and adding I_3 cuts it to [100,100]... wait but then T = [100,100]? Let's construct: I_1 = [1,100], I_2 = [1,100], I_3 = [100, 200]. T_12 = [1,100], T = [100,100]. Then cost with B={1,2,3}: 3 + g({100}); cost with B={1,2}: 2 + g([1,100]).

Hmm, but also consider: is there a better solution overall? Let's think about positions: with B = {1,2,3}, T = {100}, so type-1 ops must cover position 100, and type-2 ops cover everything else... but wait, we need to double check: with B={1,2,3}, the uncovered set V must avoid T = {100}. Yes. So cost 3 + 1 = 4 (cover position 100 with some interval containing it, e.g., I_3 covers [100,200] ⊇ {100}). So cost 4.

Alternatively B = {1,2} and type-1 covering [1,100]: if g([1,100]) = 50, cost 52. And B = {3}: cost 1 + g([100,200]).

Hmm, so we need g of arbitrary intervals. But wait — is it ever better to use many type-2 ops? Let's think about whether the general problem is NP-hard-ish. Hmm, with this structure it's probably polynomial via some clever insight.

Let me think about the key insight differently. Let's consider positions 1 and N. Hmm.

Alternative approach: think of it as a graph/DP problem. Let's think about what set of positions each op "handles".

Insight attempt: Consider the final condition per position j: need at least one chosen op good for j. Define for each op i, the set of good positions G_i: for type 1, G_i = [L_i, R_i]; for type 2, G_i = complement. So each op, when chosen as type 1, covers [L,R], as type 2, covers complement.

So the question is: min number of ops to choose such that the union of the chosen "covers" is [1,N], where each op offers a choice between an interval and its complement.

Hmm. This looks like a problem where a greedy/structural argument gives small answers. Let's think about the answer being bounded by small numbers... Let's think about how large the answer can be.

Claim attempt: The answer is at most ... hmm. Consider all intervals equal to [1,N]: then answer 1. Consider intervals forming a "spiral"? Let's think: intervals I_i = [i, N] for i=1..M with N=M. Then type-1 cover: [1,1] needed... we need to cover [1,N]: interval [1,N] exists, so answer 1. Hmm.

Consider intervals [i, i+k] sliding windows with k small: N=10^5, M=10^5 sliding windows of length 10. Then two disjoint intervals exist (i and j with j > i+10), so answer 2. Right! To avoid disjoint intervals, all intervals must pairwise intersect, i.e., all contain a common point. Then all intervals contain a common point c.

So the hard case: all intervals contain a common point c. Then any type-2 op covers everything except its interval, which contains c. So c must be covered by type-1 ops. Similarly, for any position j, if all chosen ops... hmm.

In this hard case, consider using type-2 ops. The uncovered-by-type-1 positions must be in the complement of T. Since T ⊆ each I_i and contains... T contains the common point c.

Hmm, so in the hard case, we need: [1,N] \ U(A) ⊆ complement(T), i.e., U(A) ⊇ T. And T = ∩_{i ∈ B} I_i, and T contains c.

Since T must be covered by type-1 ops and T contains c... So the cost is |B| + g(T).

Now, note: if B = {i}, cost = 1 + g(I_i). If B is a bigger set, T shrinks.

Hmm, is it possible that using 3 type-2 ops is optimal? Let's think about it more concretely. We need g(T) where T is intersection of a subset. Since all intervals contain c, T contains c.

Hmm, let's think about what happens with all intervals containing c: Let's parametrize. All intervals contain c. T = [max L over B, min R over B]. To make T small, we want max L over B large and min R over B small, i.e., pick intervals with large L and intervals with small R.

So for |B| = b, we want to pick b intervals maximizing shrinkage. For each b, the best T is: take the interval with max L (call it with L = l_max) and the interval with min R (r_min). If l_max ≤ r_min, T = [l_max, r_min] with |B| = 2. If l_max > r_min, then those two are disjoint → handled earlier (pairwise intersecting case excludes this). So in the hard case, T_best(2) = [l_max, r_min]. And for larger b, T can't be smaller than [l_max, r_min]. So actually |B| = 2 with those two intervals (max L and min R) gives the smallest possible T! And |B|=1 gives T = I_i for some i, all ⊇ [l_max, r_min].

Wait, that's a nice simplification: For b ≥ 2, the best possible T (smallest) is [max_i L_i, min_i R_i] = intersection of ALL intervals (when nonempty). But we also pay more for larger b. So for b ≥ 2, the optimal is b = 2 with T = intersection of all intervals (if nonempty; but in the "hard case" all intervals pairwise intersect so the total intersection is nonempty). Actually hold on: T = ∩_{i∈B} I_i ⊇ ∩_{all} I_i. And we want T small to make g(T) small, but g is monotone, so smallest T gives smallest g. So for any b ≥ 2, cost = b + g(T) ≥ 2 + g(T_all) where T_all is the intersection of all intervals... wait, need T_all nonempty. If T_all = ∅ then some pair is disjoint? No! For intervals, pairwise intersecting implies total intersection nonempty (Helly). So if T_all = ∅, some pair is disjoint → answer 2 case.

So the algorithm:

1. If some interval equals [1,N] → answer 1 (op 1 on that one). Actually also need to check: answer could be 1 with a type-2 op only if its interval is empty — impossible. So check if any L_i = 1 and R_i = N.

Hmm wait, careful: answer 1 could also be achieved... no, only these.

2. Else, if there exist two disjoint intervals → answer 2: choose those two as type 2 (they cover everything: union of complements = [1,N] since disjoint intervals → complements cover everything). Wait: if I_1 ∩ I_2 = ∅, then complement(I_1) ∪ complement(I_2) = [1,N]. Yes. So cost 2. But is it minimal? Yes since 1 is impossible (no [1,N] interval). So answer 2.

3. Else (all intervals share common point c): candidates:
   - Type-1 only: g([1,N]) — min number of intervals to cover [1,N]. Might be infeasible → then...
   - B = {i} for each i: 1 + g(I_i).
   - B = 2 with T = T_all = [maxL, minR]: 2 + g(T_all). (Or any B with |B| ≥ 2 gives T ⊇ T_all, cost ≥ 2 + g(T_all).)
   
   Hmm wait, but for b ≥ 2 we could also just say the best is exactly 2 + g(T_all)? We need a set B of size 2 whose intersection equals T_all? Not necessarily; B of size 2 has T = I_1 ∩ I_2 ⊇ T_all, so cost 2 + g(I_1∩I_2) ≥ 2 + g(T_all). But can we achieve 2 + g(T_all) with |B| = 2? Take B = all intervals... that's size M. Hmm. Take B = {argmax L, argmin R}: then I_{i1} ∩ I_{i2} = [max L, min R] = T_all. Yes! Since T_all = [max_i L_i, min_i R_i] and taking the two intervals achieving max L and min R gives intersection [max L, min R] = T_all. Good (as long as max L ≤ min R, which is the hard case). So the best for b ≥ 2 is exactly 2 + g(T_all).

   So overall answer = min(g([1,N]), min_i (1 + g(I_i)), 2 + g(T_all)).

Hmm nice. But wait, we should double check the b≥2 claim: cost = b + g(T) with T = ∩_{i∈B} I_i ⊇ T_all. g(T) ≥ g(T_all). And b ≥ 2. So cost ≥ 2 + g(T_all). ✓.

And b = 1: cost = 1 + g(I_i). ✓.

And b = 0: cost = g([1,N]). ✓.

Great, so the answer = min of these three families. Now the challenge: compute g(J) = min number of intervals covering interval J, efficiently, for J = [1,N], J = T_all, and J = I_i for all i (M up to 2*10^5 intervals, so M+2 computations). Each g computation is a greedy that takes O(M) or O(M log M) — total O(M²) too slow (2*10^5 * 2*10^5 = 4*10^10). Need better.

Hmm. So we need an efficient way. Note: g([1,N]) and g(T_all) can be done with greedy in O(M log M) each. But g(I_i) for all i — that's M computations. Hmm.

Standard greedy for covering [l, r] with intervals: sort intervals by left endpoint; cur = l; count = 0; while cur ≤ r: find interval with L ≤ cur maximizing R among those; if best R ≤ cur → fail; cur = best R + 1; count++.

For all queries [l, r] = I_i, that's M queries each O(M log M)... too slow in general. But maybe there's structure: The answer overall = min over these. Hmm, maybe we can bound: the answer is at most... hmm.

Hmm wait. Let's reconsider. Actually maybe the total answer is small. Let's think: In case 3 (all intervals share common point c), what's the min? Let's see: T_all = [maxL, minR] nonempty. g(T_all) ≤ ? Hmm, T_all ⊆ I_i for each i, so g(T_all) ≤ min_i g(I_i) ≤ min_i 1 = 1?? Wait, is g(I_i) ≤ 1? Since T_all ⊆ I_i, can we cover T_all with a single interval? Not necessarily one of the given ones... Hmm, g(T_all) is the min number of given intervals whose union covers T_all. Each given interval contains T_all? No: each given interval I_i ⊇ T_all since T_all = ∩ of all. YES! T_all is the intersection of all intervals, so every interval contains T_all. So g(T_all) = 1: use any single interval, e.g., I_1, which covers T_all. 

So in case 3, the answer ≤ 2 + 1 = 3. And also min_i (1 + g(I_i)) ≤ 1 + g(I_i) for each i; g(I_i) ≥ 1 (can't be 0 unless I_i empty). Hmm, so 1 + g(I_i) ≥ 2. So candidates: 2 (if some I_i can be covered by a single interval... g(I_i) = 1 always? Is every interval I_i coverable by one interval? I_i itself is an interval, so yes g(I_i) = 1 using I_i itself!). 

Oh wait, g(I_i) = 1 trivially: use op i as type 1, covering [L_i, R_i] = I_i. So min_i (1 + g(I_i)) = 1 + 1 = 2. So in case 3, answer ≤ 2 always?

Hold on. Let's re-derive: B = {i}, T = I_i. Need U(A) ⊇ T = I_i, and A can be {i} itself (type 1 on op i)? But wait, op i is in B as type 2 — we can't use it twice! Oops. Each op gets exactly one operation. So if op i is type 2, we can't also use it as type 1 to cover T.

Hmm right. So A and B are disjoint sets. Let me redo.

Constraint: A ∩ B = ∅ (each op used once).

So cost = |A| + |B| with A ∩ B = ∅, and [1,N] \ U(A) ⊆ complement(T_B) i.e. T_B ⊆ U(A).

So for B = {i}: need A ⊆ ops\{i} with U(A) ⊇ I_i. Cost 1 + (min # ops from the rest covering I_i).

Hmm. That changes things. Let me redo the analysis.

Case: |B| = 1, B = {i}: need to cover I_i using other ops as type 1. Cost 1 + h_i where h_i = min # ops (excluding i) of type 1 whose union ⊇ I_i.

Hmm. And |B| ≥ 2: T = ∩ B ⊇ T_all. And we need U(A) ⊇ T where A ∩ B = ∅.

Hmm, so the analysis "best T is T_all" still holds but the covering must use ops not in B. Since T_all ⊆ every interval, we could take B = {i1, i2} (argmax L, argmin R, distinct indices... careful if max L and min R achieved by the same op, i.e., that op is [maxL, minR]... then B has size 1 for that T). Hmm.

OK so let's think again: In case 3 (T_all nonempty): take any two ops i, j (say 1 and 2) as type 2 (B = {1,2}, T = I_1 ∩ I_2 ⊇ T_all), and then A must cover T. Can we cover T with a single op k ∉ {1,2}? Since every op's interval contains T_all, but I_1 ∩ I_2 might be smaller than T_all. Hmm, we want T = T_all exactly, and then A = {any op not in B} covering T_all — that works since every interval contains T_all. So: B = {i1, i2} where i1 = argmax L, i2 = argmin R, i1 ≠ i2, then I_{i1} ∩ I_{i2} = [maxL, minR] = T_all, and A = {any third op} covers T_all. Cost 3. But that requires M ≥ 3. If M ≤ 2... let's handle small cases separately.

So in case 3, answer ≤ 3 (when M ≥ 3). And could be 2 or less. Hmm. And case (b=0): cover [1,N] with type-1 ops: might be more than 3 or infeasible.

So the answer is at most 3 in case 3 (with M ≥ 3)! And in cases 1,2 the answer is ≤ 2. So overall the answer is at most 3!

Wait, but that contradicts my earlier thought that the answer could be large. Let's double check with sample 3: intervals [1,3],[2,5]: they intersect ([2,3] nonempty), so case 3. M = 2. So answer ≤ ... let's compute. Options: 
- b=0: cover [1,5] with type-1: need [1,3] ∪ [2,5] = [1,5]. Both. Cost 2.
- b=1: B={1}, T = [1,3], A must cover [1,3] using op 2 as type 1: [2,5] ⊇ [1,3]? No (1 not in [2,5]). So infeasible for A={2}. A={2} covers [2,5], missing 1. So no. Similarly B={2}: A={1} covers [1,3], T=[2,5] ⊄ [1,3]. No.
- b=2: T = [1,3]∩[2,5] = [2,3], A must cover [2,3] but A ⊆ ops\{1,2} = ∅. Infeasible.
So answer 2 via b=0. ✓ Matches sample.

Sample 4: intervals [1,3],[2,4], intersect at [2,3]. Case 3. Options: b=0: cover [1,4]... union [1,3]∪[2,4] = [1,4], missing 5. Infeasible. b=1: B={1}, T=[1,3], A={2}: [2,4] doesn't cover 1. No. B={2}: A={1}: [1,3] doesn't cover 4. No. b=2: A empty, T=[2,3] must be ⊆ U(A) = ∅. No. So -1. ✓.

Sample 1: N=5, intervals [2,4],[3,5],[1,4],[2,5]. Common point? maxL = 3, minR = 4 → T_all = [3,4] nonempty. Case 3. Answer 2: ops "2 0 1 0": B = {1} (type 2 with [2,4]), A = {3} (type 1 [1,4]). Check: T = I_1 = [2,4] ⊆ U(A) = [1,4] ⊇ [2,4]. ✓ Cost 2. And answer 1? No single op covers everything. So 2. ✓.

Sample 2: N=5, intervals [1,3],[1,5],[2,4],[3,5]. Interval [1,5] exists → answer 1: op 1 on op 2. Output "0 1 0 0". ✓.

Great, so the answer is at most 3 in general (when feasible)! Actually let's double-check the claim: in case 3 with M ≥ 3, answer ≤ 3. In case 3 with M = 2: T_all = I_1 ∩ I_2 nonempty; options: b=0: cover [1,N] with both; b=1: B={1}, A={2}: need I_2 ⊇ I_1 — since I_1 ∩ I_2 ≠ ∅ and I_2 ⊇ I_1 means T_all = I_1; hmm; b=2: A empty, need T_all = ∅, false. So answer is 0-cover or 1+something. Fine.

So the answer ∈ {1, 2, 3} or -1. That simplifies enormously! We just need to check whether answer 1, 2, or 3 is achievable, in that order.

Hmm wait, but is it always ≤ 3 when feasible? Let's carefully re-derive case 3 with M ≥ 3: B = {argmaxL, argminR} as type 2 (two distinct ops since M ≥ 3 there's a third op for A). Hmm, but what if argmaxL == argminR index (the same op achieves both)? Then choose B = {that op, any other op}: T = I_{i1} ∩ I_{i2} ⊇ T_all. Then A must cover T. Hmm, T might be smaller than T_all... but we need A to cover T; A = {any third op} covers... we need T ⊆ I_{i3}. Since T ⊆ I_{i1} ∩ I_{i2} and hmm, is T ⊆ I_{i3}? Not necessarily.

Let's redo: we want to guarantee cost 3 in case 3 (M ≥ 3). Choose B = {i, j} with i = argmax L, j = argmin R. If i ≠ j, T = [maxL, minR] = T_all ⊆ I_k for every k. So A = {k} for any third k works: U(A) = I_k ⊇ T_all = T. ✓ Cost 3.

If i = j (same op achieves both max L and min R; so that op is [maxL, minR], and all other ops contain it): then pick B = {i, k} for any other op k. T = I_i ∩ I_k = I_i (since I_i ⊆ I_k) = [maxL, minR] = T_all. Then A = {third op m} with m ∉ {i,k}: I_m ⊇ T_all = T. ✓ Cost 3. Good.

So in case 3 with M ≥ 3: answer ≤ 3. 

Now let's handle general feasibility and minimality. The answer is min over:
- K=1: exists op i with (op1 covering [1,N]: L_i=1,R_i=N) or (op2 covering [1,N]: L_i > R_i, impossible). So K=1 iff ∃i: L_i=1 and R_i=N.
- K=2: two sub-cases:
  (a) b=0: ∃ two ops as type-1 covering [1,N]: i.e., ∃ i≠j with I_i ∪ I_j = [1,N]. Since they need to cover [1,N] as union of two intervals: need min L = 1, max R = N, and they must overlap or touch: I_i ∪ I_j = [1,N] requires either the intervals are "adjacent/overlapping": if L_i ≤ L_j then need L_i = 1 and R_j = N and R_i ≥ L_j - 1 (so the union is contiguous). Let's just check: union of two intervals = [1,N] iff {L_i, L_j} covers... conditions: min(L_i,L_j) = 1, max(R_i,R_j) = N, and the union is an interval: need L_i ≤ R_j + 1 and L_j ≤ R_i + 1 (adjacent or overlapping). Actually union of two intervals [a,b],[c,d] with a ≤ c: it's [a,d] contiguous iff b ≥ c-1. So condition: (min L = 1, max R = N, and overlap/adjacency).
  
  Hmm, but careful: also b=0 with one op? That's the K=1 case.
  
  (b) b=1: B={i}, A={j}, j≠i, need T = I_i ⊆ I_j: cost 2. So ∃ i≠j with I_i ⊆ I_j.
  (c) b=2: B={i,j}, A=∅, need T = I_i ∩ I_j = ∅: two disjoint intervals. Cost 2.
  
  So K=2 iff (a) or (b) or (c).
  
- K=3: sub-cases:
  (a) b=0 with 3 type-1 ops covering [1,N].
  (b) b=1: B={i}, A = 2 ops covering I_i: need 2 ops (from the rest) covering I_i.
  (c) b=2: B={i,j}, A = 1 op covering I_i ∩ I_j.
  
Also need to double check the case analysis: are there solutions with b=1 and |A| = 2 in case (b)? Yes as described.

Hmm, and also: b=2, |A|=1 — need T = I_i∩I_j ⊆ I_k. Note that's always satisfiable when I_i ∩ I_j is contained in some other interval. Hmm.

This is getting complicated but manageable. Since answer ≤ 3, we need to check feasibility for K=1,2,3 and report -1 if none.

Wait, but is it guaranteed that if feasible then K ≤ 3? We showed in case 3 (T_all ≠ ∅) with M ≥ 3, K ≤ 3. In case T_all = ∅, there are two disjoint intervals → K ≤ 2 (case c). And in case T_all ≠ ∅ with M ≤ 2: M=1: T_all = I_1 ≠ ∅. Then possible ops: only op 1. Options: op1 type1: covers [L_1,R_1], need = [1,N] → K=1 if I_1 = [1,N]. op1 type 2: covers complement, need complement = [1,N] → L_1 > R_1 impossible. So feasible only if I_1 = [1,N], else -1. M=2: T_all = I_1 ∩ I_2 ≠ ∅. Options: K=1 if one is [1,N]; K=2 via (a) two type-1 covering, (b) containment, (c) disjoint (no, they intersect); K=3 requires b≥... with M=2, b=2 means A empty and T=∅ (no). b=1 with |A|=1 covered. So K ≤ 2 or -1 for M=2. So overall: feasible → K ≤ 3. Good.

But hold on: is it true that in case 3 with M ≥ 3, we could also have K=1 or 2 — we just take the min. So the algorithm:

For K in 1, 2, 3: check if achievable. Output the first achievable with the corresponding op assignment. If none, output -1.

Now, how to check each efficiently?

Let me define the problem precisely: we need to find a set of ops with assigned types such that all positions are covered, with total cost (number of non-zero ops) = K.

Equivalently: choose A (type 1, |A| = a) and B (type 2, |B| = b), disjoint, a + b = K, and coverage condition: T_B ⊆ U(A) where T_B = ∩_{i∈B} I_i (with convention: if B = ∅, condition is U(A) = [1,N]).

Since a ≤ 3 and b ≤ 3 (total ≤ 3), we can enumerate structurally. But we need efficient checks. Let's think about how to check "∃ A, B disjoint with a+b = K and condition".

Given K ≤ 3, let's enumerate (a, b) pairs: (0,K), (1,K-1), (2,K-2), (3,K-3) with a+b=K, a,b ≥ 0.

Check conditions:

Case a=0: need T_B = ∅ with |B| = K. K=1: impossible (single interval nonempty). K=2: ∃ two disjoint intervals. K=3: ∃ three intervals with empty intersection — but that's implied by two disjoint; so if K=2 fails then K=3 with a=0 fails too (if 3 intervals have empty intersection, then by Helly for intervals... hmm, pairwise? For intervals, a family has empty intersection iff some two are disjoint (Helly number 2). So ∃ 3 with empty intersection ⟺ ∃ 2 disjoint. So same as K=2.)

Case a=1, b=K-1: need ∃ i ∈ A (single op), ∃ B of size K-1 disjoint from {i}, with T_B ⊆ I_i.
 - K=1: b=0: I_i = [1,N].
 - K=2: b=1: ∃ i≠j with I_j ⊆ I_i (B={j}, A={i}, need I_j ⊆ I_i).
 - K=3: b=2: ∃ i, and {j,k} ⊆ others, with I_j ∩ I_k ⊆ I_i.

Case a=2, b=K-2:
 - K=2: b=0: two ops covering [1,N].
 - K=3: b=1: ∃ i ∈ B, {j,k} ⊆ others, with I_i ⊆ I_j ∪ I_k.

Case a=3, b=0:
 - K=3: three ops covering [1,N].

So we need to check these conditions efficiently:

(1) ∃ two disjoint intervals: Easy. Sort by L; check if any R_i < L_j for some pair: sort by R ascending, then check if the min L over intervals with R < current... Simply: sort intervals by R; scan, keeping min L seen so far; if for some interval, min L (over previous with smaller R) > R_current, then they're disjoint. Yes.

(2) ∃ i≠j with I_j ⊆ I_i: For each interval, check if it's contained in another (with different index; careful about duplicates: if two identical intervals, then I_j ⊆ I_i holds with i≠j — yes that works since they're different ops). Condition: ∃ j such that min L over others ≤ L_j and max R over others ≥ R_j. Compute sorted structure: for each j, need min_{i≠j} L_i ≤ L_j and max_{i≠j} R_i ≥ R_j. Compute global min L (with second min) and global max R (with second max) to handle i≠j. Then check for each j: (minL_excluding_j ≤ L_j) and (maxR_excluding_j ≥ R_j). If any j satisfies → yes with B={j}, A={i} being the argmin/argmax (need both conditions satisfied by the same i? Hmm! Careful: we need a single i with L_i ≤ L_j and R_i ≥ R_j. The i achieving min L might differ from i achieving max R. Hmm.)

So condition: ∃ j, ∃ i ≠ j: I_j ⊆ I_i. Equivalent to: for each j, ∃ i ≠ j with L_i ≤ L_j and R_i ≥ R_j. 

Approach: Sort intervals by L ascending (tie-break by R descending). Then for the check with j: we need some i ≠ j with L_i ≤ L_j and R_i ≥ R_j. Consider the prefix of sorted-by-L intervals up to j's position... Let's do: sort by L asc, R desc. Then for a given j at position p, the candidates i with L_i ≤ L_j are those with index ≤ some bound. Among those (excluding j), we need max R ≥ R_j. So compute prefix max of R over sorted array, excluding position p. Then check prefixmax(≤ p-1 or over [0..q] excluding p) ≥ R_j where q = last index with L ≤ L_j. That's computable in O(M log M) total. Fine.

Actually simpler: since we want min over all these conditions, maybe just do a few O(M log M) passes.

(3) ∃ i,j,k distinct with I_i ∩ I_j ⊆ I_k: hmm. Equivalently ∃ i, j, k distinct: [max(L_i,L_j), min(R_i,R_j)] ⊆ [L_k, R_k]. Since we want to know if it's possible, note that I_i ∩ I_j ⊆ I_k requires... Hmm. We want to check existence of 3 distinct ops with that property. 

Note that I_i ∩ I_j ⊆ I_k. To make it easiest: we want I_i ∩ I_j small, i.e., i and j should be the extreme ones (max L, min R). And then I_k should be big. Hmm, but also i, j, k distinct.

Let's think: we want ∃ distinct i,j,k with I_i ∩ I_j ⊆ I_k. 

Claim: it suffices to consider the "best candidates". Let's think about choosing i and j to minimize I_i ∩ I_j and then check whether some third interval contains it. Hmm, but the third interval also matters.

Alternative approach: enumerate over k (the type-1 op) — too many.

Hmm, let's think differently: we want to know if I_i ∩ I_j ⊆ I_k for distinct i,j,k. Note the intersection is [max(L_i,L_j), min(R_i,R_j)]. Let's denote for the pair (i,j): l = max(L_i,L_j), r = min(R_i,R_j). Condition: L_k ≤ l and r ≤ R_k, with k ∉ {i,j}.

So: we need to find a pair (i,j) and a third k with L_k ≤ max(L_i,L_j) and min(R_i,R_j) ≤ R_k.

Note: The pair (i,j) that minimizes the intersection in the "containment" sense: we want max(L_i,L_j) small?? No wait: we need L_k ≤ max(L_i,L_j) — larger is easier for k to contain. And min(R_i, R_j) ≤ R_k — smaller is easier. So we want max(L_i,L_j) as LARGE as possible and min(R_i,R_j) as SMALL as possible: i.e., i = argmax L, j = argmin R. That gives the smallest intersection [maxL, minR] = T_all, which is contained in every interval. So if M ≥ 3, then take i = argmax L, j = argmin R; if i ≠ j, pick any k ∉ {i,j} — then T_all ⊆ I_k ✓. If i = j (single op has both max L and min R), then we need a pair with distinct indices: take i = the op with max L, j = any other op. Then I_i ∩ I_j = I_i ∩ I_j ⊆ I_i = [maxL, minR]... wait I_i = [maxL, R_i] where R_i = minR (since i is argmin R too). So I_i ∩ I_j = I_i. Then we need k ∉ {i,j} with I_i ⊆ I_k. Hmm, I_i ⊆ I_k requires L_k ≤ maxL and minR ≤ R_k, i.e., k has L_k ≤ maxL (true for all since maxL is max) and R_k ≥ minR (true for all since minR is min). So any k works! But we need k ∉ {i,j}: with M ≥ 3, exists. ✓.

So condition (3) [a=1,b=2 case] is always true when M ≥ 3!? Wait, let's double check: if M ≥ 3, choose i = argmax L, j = argmin R, k = any third distinct index. Then T_all = [maxL, minR] ⊆ I_k always (since maxL ≤ L_k? NO: maxL is the max of all L, so L_k ≤ maxL, not ≥!). Hmm, I made an error. T_all ⊆ I_k requires L_k ≤ maxL (✓ since maxL is max over all L) and minR ≤ R_k (✓ since minR is min over all R). Yes! T_all = [max_i L_i, min_i R_i], and for any k: L_k ≥ maxL?? No: maxL = max over all i of L_i ≥ L_k. So L_k ≤ maxL ✓. And minR = min over all R_i ≤ R_k ✓. So T_all ⊆ I_k for all k. ✓✓. Great, so indeed T_all ⊆ every interval. I said this before. So condition (3) with a=1, b=2: need distinct i, j, k with I_i ∩ I_j ⊆ I_k. Take i = argmaxL, j = argminR, k = any other. If i, j, k distinct: I_i ∩ I_j = T_all ⊆ I_k ✓. If i = j: then take j' = any index ≠ i; I_i ∩ I_{j'} = I_i (since I_i ⊆ I_{j'}? Let's verify: I_i = [maxL, minR]. I_{j'} = [L_{j'}, R_{j'}] with L_{j'} ≤ maxL and R_{j'} ≥ minR. So I_i ⊆ I_{j'} ✓). So I_i ∩ I_{j'} = I_i = [maxL, minR] = T_all ⊆ I_k for k third index ✓. If also minR index... anyway with M ≥ 3 we can always find distinct i,j,k. So condition (3) a=1,b=2 always true when M ≥ 3!

Wow. So for M ≥ 3: K ≤ 3 always (feasible). And K=3 is achievable. So we just need to check K=1 and K=2, and if both fail, answer is 3 with the explicit construction.

Wait, but careful: is the case a=1,b=2 always feasible for M≥3? Yes as shown. Great, so:

- If M ≥ 3: answer ∈ {1, 2, 3}; check 1, check 2, else output 3 with construction (i=argmaxL, j=argminR, k=third index: i,j as type 2, k as type 1). Hmm wait, but need to double check the coverage condition fully: A = {k}, B = {i,j}, condition: [1,N] ⊆ U(A) ∪ complement(T_B) where T_B = I_i ∩ I_j. Since T_B ⊆ I_k = U(A) ✓. Yes.

Hmm wait, but I should double check the case where the answer might be less than 3 but our checks for K=1, K=2 are incomplete. Let's carefully enumerate K=2 possibilities again:

K=2 options:
(a, b) ∈ {(0,2), (1,1), (2,0)}.
- (0,2): B = two ops with empty intersection (disjoint intervals). Condition: ∃ i≠j: I_i ∩ I_j = ∅.
- (1,1): A = {i}, B = {j}, i≠j, need I_j ⊆ I_i.
- (2,0): A = two ops, need I_i ∪ I_j = [1,N].

K=1: (0,1): B={i}, need I_i = ∅: impossible. (1,0): A={i}, I_i = [1,N].

So checks:

Check1: ∃ i: L_i == 1 and R_i == N → answer 1, op = 1 at i, others 0.

Check2a: ∃ i≠j disjoint intervals.
Check2b: ∃ i≠j with I_j ⊆ I_i.
Check2c: ∃ i≠j with I_i ∪ I_j = [1,N] (i.e., min(L)=1... precisely: (L_i=1 or L_j=1) and (R_i=N or R_j=N) and they overlap/are adjacent: [L_i, R_i] ∪ [L_j, R_j] is contiguous, meaning max(L_i,L_j) ≤ min(R_i,R_j)+1).

Hmm, and also for K=2 we should double check (0,2) covers the case where two intervals are disjoint: then B={i,j} type 2 covers everything. ✓.

Then if none, and M ≥ 3, answer 3 via construction. If M ≤ 2 and none of the checks pass → -1.

Wait, for M ≤ 2, K=3 requires... a+b=3 with a+b ≤ M = 2 → impossible. So -1. Actually if M=2, K=3 impossible since we can use at most 2 ops. So output -1. Similarly M=1: K ≤ 1.

Hmm, but hold on. Let me reconsider whether the answer could be > 3 in some feasible case... We showed: if M ≥ 3, K ≤ 3 always. If M = 2, K ≤ 2 or infeasible. If M=1, K ≤ 1 or infeasible. So the max possible answer is 3. ✓.

Hmm nice, that's a neat result. But wait, I want to double check the condition derivation once more, especially the "b ≥ 1 ⟹ T_B ⊆ U(A)" claim.

Position j is covered iff (∃ i ∈ A with L_i ≤ j ≤ R_i) or (∃ i ∈ B with NOT(L_i ≤ j ≤ R_i)).

The second: ∃ i ∈ B with j ∉ I_i ⟺ j ∉ ∩_{i∈B} I_i = T_B. So j covered iff j ∈ U(A) or j ∉ T_B. So all covered ⟺ T_B ⊆ U(A) (when B nonempty). ✓. When B empty: all covered ⟺ U(A) = [1,N] ✓.

Great.

Now let's also double-check the K=3 construction requires the ops to be distinct indices i, j, k, and the types: ops i and j get type 2, op k gets type 1, rest type 0.

Let me re-verify with an example: M=3, intervals all [1,1] with N=5? Then maxL = 1, minR = 1. i = argmaxL = 0, j = argminR = 0 (same index). Take j' = 1 (another index ≠ 0), k = 2. B = {0, 1}, A = {2}: T_B = [1,1]∩[1,1] = [1,1] ⊆ I_2 = [1,1] ✓. So covered? Let's verify: op0 type 2 on [1,1]: sets x_2..x_5 = 1. op1 type 2 same: same. op2 type 1 on [1,1]: sets x_1 = 1. All ones ✓. Cost 3 ✓. And is 2 achievable? Check2b: I_1 ⊆ I_0 ✓ (identical) — so K=2: A={0} type 1 covering [1,1], B={1} type 2 covering [2,5]. Indeed cost 2. ✓ Good.

Now let's make sure about the K=2 checks being complete and correct, and efficiently computable.

Check2b: ∃ i ≠ j with I_j ⊆ I_i, i.e., L_i ≤ L_j and R_i ≥ R_j.

Efficient: sort by L ascending; for ties, ... Let's do: compute for each j whether ∃ i≠j with L_i ≤ L_j and R_i ≥ R_j.

Method: sort indices by (L asc, R desc). Then for each position p in the sorted array (index j), we need among indices with L ≤ L_j (i.e., sorted positions 0..q where q is the last position with L ≤ L_j), excluding p, whether max R ≥ R_j. Compute prefix max of R in sorted order: prefmax[p] = max(R[0..p]). Then for j at position p: candidates are positions 0..q minus {p}. If p < q: max(R[0..q] excluding p) — we can use prefmax[q] and if that's attained at p... simpler: compute suffix-from-left prefix max, and also we can compute "max of R[0..q] excluding p" as: if prefmax[q] is achieved at index ≠ p then fine; else use second approach. Alternative cleaner: since ties in L are sorted with R descending, for j at position p with L_j: all indices with L < L_j come before all with L = L_j. Hmm.

Simpler approach: Let's handle it as: sort by L asc, R desc. For j at sorted position p, let q = (last index with L ≤ L_j). The set {i : L_i ≤ L_j} = sorted positions 0..q. Excluding p, max R over 0..q \ {p}. Compute prefix maxima array P where P[t] = max(R_sorted[0..t]). Then max over 0..q excluding p = max(P[p-1], max over p+1..q). For the latter, we can precompute suffix "min R"? Hmm, we need max over a suffix range excluding p — we can compute the array P and note that max over [p+1, q] — hmm, we need range max queries. Alternatively, note that in sorted order with R descending within same L, the max over [p+1,q] is ≤ R_sorted[q]. Hmm.

Alternative simpler: For each j, we want ∃ i≠j: L_i ≤ L_j and R_i ≥ R_j. Equivalently: define M1 = the pair (L, R) lexicographic-ish... Hmm.

Alternative approach: Consider sorted order by L asc, R desc. Then for the sorted array, prefix max of R: P. For j at position p: check if P[q] ≥ R_j where q = last index with L ≤ L_j... but if P[q] is achieved at p itself, we need to check the next best. Hmm, but here's the thing: if P[q] = R_sorted[t] for some t ≤ q, and t ≠ p, then done. If P[q] = R_p (only at p) meaning R_p > all others in 0..q... then we need to check max over the rest.

Let me instead just do: for each j, we need max_{i≠j, L_i ≤ L_j} R_i ≥ R_j. 

Trick: We can consider two cases: i with L_i < L_j, and i with L_i = L_j, i ≠ j.
- Case L_i < L_j: need max{R_i : L_i < L_j} ≥ R_j. Compute prefix max of R grouped by L value: sort by L; compute for each distinct L value the max R among smaller L values. Then condition: that max ≥ R_j.
- Case L_i = L_j, i ≠ j: need max{R_i : L_i = L_j} > ... need ≥ R_j and there's another op with same L: if the max R within the group is ≥ R_j and either the argmax ≠ j or the group has size ≥ 2 (then if argmax = j and group size ≥2, take another with R ≥ ... hmm, need R_i ≥ R_j for some i ≠ j; if j is the unique max in the group, then no other has R ≥ R_j unless equal. So: need max over group excluding j ≥ R_j). Since R_j ≤ max of group; if j is not the argmax position, fine; if j is the argmax, then need second max ≥ R_j i.e. there's a tie.

This is doable but let's simplify: We want to know if ∃ j and i≠j with I_j ⊆ I_i. 

Alternative: The condition "∃ i≠j: I_j ⊆ I_i" — note that if two intervals are identical, it's true. Also if there are duplicates. Let's think of a cleaner way: sort intervals by L asc and R desc. Then process from left to right maintaining best = max R seen so far among processed (with strictly smaller L, or same L earlier which has R ≥ current due to descending order). Hmm.

Let me think: after sorting by (L asc, R desc), for j at position p, the set of i with (L_i < L_j) is positions [0, first_p - 1], and (L_i = L_j, i≠j) is positions within j's group excluding p, which have R ≤ R_j.

So condition for j: (maxR over positions [0, first_p-1] ≥ R_j) OR (within group, exists i≠j with R_i ≥ R_j → which means R of the first element of the group ≥ R_j and it's not j, or a tie). Within a group sorted by R desc, the first element has the max R. So condition: if p is not the group's first element, then group first R ≥ R_j automatically? Not necessarily: R_first ≥ R_p since sorted desc ✓. So if p is not the group's first index, condition satisfied via case L_i = L_j. If p IS the group's first index: then within group, need second element's R ≥ R_j → tie with the second element (R_2 ≥ R_1 = R_j means R_2 = R_j) — hmm, or no.

So: condition for j: (prefmax of R over positions before j's group ≥ R_j) OR (p is not group start) OR (group has ≥2 elements with the second having R ≥ R_j, i.e., R_{p+1} ≥ R_j = R_p, i.e., R_{p+1} == R_p).

Fine, that's manageable. But actually, maybe there's a much simpler approach for all these checks given the small answer values: we could just check a limited set of candidate pairs!

Hmm, think: for check2b (I_j ⊆ I_i), we need to find some pair. Equivalent formulation: ∃ i such that some other interval is inside I_i. Hmm.

Alternatively: for each i, the best candidate j is the one with min L and max R among others... no, we need both conditions with the same i.

Let me think about check2b differently: ∃ i ≠ j: L_i ≤ L_j and R_i ≥ R_j. 

Sort by L asc, R desc. Then iterate p from 0 to M-1: maintain prefixmaxR = max R over positions [0, p]. For j at position p, we want max R over positions in j's group's... ugh.

Cleaner: Let's compute, for each j: a_j = max{R_i : L_i ≤ L_j} (over all i including j itself, which is ≥ R_j). If a_j > R_j... hmm, if a_j ≥ R_j and the argmax is ≠ j, done. If the argmax must be j (a_j = R_j attained only by j among those with L_i ≤ L_j)... 

OK here's a cleaner idea: compute for each j the value a_j = max{R_i : L_i ≤ L_j, i ≠ j} and check a_j ≥ R_j. Compute via: sort by L asc, R desc. Let P[t] = prefix max of R over positions 0..t. For j at position p: 
- max over positions [0, p-1]: = P[p-1] (if p>0).
- max over positions [p+1, end] restricted to L ≤ L_j: hmm.

Since positions after p with L ≤ L_j are those in p's group after p (since sorted desc by R within group, and groups ordered by L asc). So:
- If p is the last position in its group: a_j = P[p-1] (max over all before, including earlier groups and possibly... wait, positions before p include earlier groups (all with L ≤ L_j) and earlier members of its group. All have L ≤ L_j ✓. So a_j = P[p-1].
- Else (p not last in group): a_j = max(P[p-1], R of positions p+1..q). Since sorted desc within group, and q is the last of the group: max over [p+1, q] = R_{p+1} (since R desc). And positions after q have L > L_j. So a_j = max(P[p-1], R_{p+1}) = max over [0,p-1] ∪ {p+1}.

Since R_{p+1} ≤ R_p, hmm.

OK, this is all doable. But maybe there's an even simpler characterization. Let's think about it as: we want to determine if the set of intervals has a "nested pair" (i ⊂ j or equal). 

Alternative approach: sort by L asc, R desc. Then for each j at position p, we need to know if any i ≠ j with L_i ≤ L_j has R_i ≥ R_j. Since sorted, all i in positions [0, q] have L_i ≤ L_j. So we need max{R over [0,q] \ {p}} ≥ R_j. Now, max over [0,q]: if that's achieved at a position other than p → yes. If achieved only at p (i.e., R_p is the strict max in [0,q]) → then check max over [0,p-1] and [p+1,q] — which is what I described.

Let me just implement: sorted array (L, R) with index. Compute prefmax. For each p: q = last index with L ≤ L_p (can compute with bisect on the sorted L array, but L is sorted so use two pointers / np.searchsorted). Then let best = prefmax[q]. If best ≥ R_p and the argmax position ≠ p → yes. To avoid argmax tracking: compute bestExcl = max(prefmax[p-1] if p>0 else -inf, prefmax_from_q_excluding...). Hmm.

Simplest: compute two arrays:
- preMax[t] = max R over [0..t].
- For the "excluding p" part within [0..q]: note that if preMax[q] > R_p, then done (yes). If preMax[q] == R_p, then the argmax could be p or another with equal R. We need to check if any other position in [0,q] has R ≥ R_p... Hmm, but if preMax[q] == R_p, then positions in [0,q] all have R ≤ R_p, and we need one with R = R_p other than p. That means: count of positions in [0,q] with R == R_p ≥ 2, or... hmm, or actually we need max over [0,q]\{p} ≥ R_p, which given all ≤ R_p means = R_p attained elsewhere.

OK let me think about whether all this complexity is needed. Since we want to detect existence, maybe a simpler sufficient/necessary approach:

For check2b: ∃ i≠j with I_j ⊆ I_i. Note we can restrict to: consider the interval with maximum R (call it i*, with max R = Rmax; if ties, any). And the interval with min L. Hmm:

If I_j ⊆ I_i, then L_i ≤ L_j ≤ R_j ≤ R_i. Hmm.

Let's think: Let i be the index with max R (any if ties, but careful). Claim: if any containment pair (i,j) exists with i≠j, then... hmm, not necessarily involving the max-R interval.

Example: intervals [1,5], [2,3], [2,4]. Containment: [2,3] ⊆ [1,5] ✓ and [2,3] ⊆ [2,4] ✓. Max R = 5 for [1,5]; min L = 1 for [1,5]. 

Another example: intervals [1,4], [2,10], [3,5]. Containment: [1,4] ⊆ [2,10]? No (L 1 < 2). [3,5] ⊆ [1,4]? No (R 5 > 4). [3,5] ⊆ [2,10] ✓ (L 2 ≤ 3, R 10 ≥ 5 ✓). [1,4] ⊆ ... no. So containment exists with i = [2,10] = max R interval. 

Hypothesis: if a containment pair exists, does one exist where i is the max-R interval (or one of them)? Suppose I_j ⊆ I_i with i≠j. Let i' be any interval with R_{i'} = Rmax ≥ R_i. Then is I_j ⊆ I_{i'}? Need L_{i'} ≤ L_j. Not necessarily. Hmm.

Counter: intervals: A = [1, 10], B = [5, 6], C = [0, 3]. Containment: B ⊆ A ✓. Max R = 10 (A). So i = A works. Let me construct a case where the containment doesn't involve max-R interval: need I_j ⊆ I_i where R_i < Rmax. And no containment with the max-R interval as i. E.g., intervals: [2,5] (i), [3,4] (j) → containment. Max R = 5 → i = [2,5]. Hmm, the max-R interval has larger R; the issue is its L might be big. E.g., intervals: [5, 9] (i2, max R), [2, 5] (i), [3,4] (j): containment [3,4] ⊆ [2,5] ✓ and [3,4] ⊆ [5,9]? No. So containment pair exists not involving the max-R interval as container. But [3,4] ⊆ [2,5] where [2,5] has R=5. Hmm.

So general approach needed. Let's just do the O(M log M) computation with the "exclude self" logic. Or simpler: 

Alternative: for check2b, iterate over candidate containers i and check if any other j is inside. For a fixed i, the condition "∃ j≠i with L_j ≥ L_i and R_j ≤ R_i" — we can compute: among all j ≠ i, min L... no, we need a j with L_j ≥ L_i and R_j ≤ R_i. 

Hmm, here's a cleaner formulation: Consider sorting all intervals by L asc, R desc. Then for j to be inside some other i: we need max{R_i : L_i ≤ L_j, i≠j} ≥ R_j.

Let me implement with the sorted array and prefix maxima carefully:

sorted positions 0..M-1 by (L asc, R desc).
preMax[t] = max(R_sorted[0..t]).

For j at sorted position p:
  q = last position with L ≤ L_p (via bisect on sorted L array).
  If preMax[q] ≥ R_p:
      we need to know whether some position in [0..q], ≠ p, has R ≥ R_p. Since preMax[q] ≥ R_p:
      - If p > 0 and preMax[p-1] ≥ R_p → yes.
      - Else, need positions in [p+1..q] with R ≥ R_p. Since R sorted desc within group and all in [0..q] have L ≤ L_p: positions in [p+1..q] are in the same group (L = L_p), so their R ≤ R_p. So condition: R_sorted[p+1] ≥ R_p (i.e., there's a tie or... if p+1 ≤ q then R_sorted[p+1] ≤ R_p; equality means yes).
      So: yes if preMax[p-1] ≥ R_p (p>0) or (p+1 ≤ q and R_sorted[p+1] == R_p)... 

Hmm wait, that's not right either: positions in [p+1..q] all have L ≤ L_p, and since sorted by L asc, and q is the last with L ≤ L_p, positions p+1..q have L ≤ L_p; but they could have L < L_p?? No — sorted by L asc, position p has L = L_p, so positions > p have L ≥ L_p, combined with ≤ L_p gives L = L_p. ✓ So they're in the same group, sorted by R desc → R_sorted[p+1] ≤ R_p. So the condition is R_sorted[p+1] ≥ R_p ⟺ R_sorted[p+1] == R_p.

Hmm, but hold on: this analysis assumed that preMax[q] ≥ R_p and preMax[p-1] < R_p implies the max in [0..q] is attained at p. Then we look at [p+1..q] for a value ≥ R_p. Fine. But wait: what if preMax[q] ≥ R_p and preMax[p-1] < R_p but max is attained at position t < p... no, preMax[p-1] < R_p ≤ preMax[q] means the max over [0..q] is attained at some position in [p..q]. If preMax[q] ≥ R_p: either preMax[q] > R_p attained at position ≠ p (then yes) or preMax[q] = R_p attained possibly at p only.

So the check: (preMax[p-1] ≥ R_p) OR (preMax[q] > R_p) OR (p+1 ≤ q and R_sorted[p+1] ≥ R_p). Wait if preMax[q] > R_p then the max is attained somewhere in [p..q] with value > R_p, which is ≠ p → yes. So condition simplifies: yes ⟺ preMax[p-1] ≥ R_p OR preMax[q] > R_p OR (p+1 ≤ q and R_sorted[p+1] ≥ R_p). Since the last one is subsumed... hmm, R_sorted[p+1] ≥ R_p combined with preMax[q] ≥ R_p: if R_sorted[p+1] ≥ R_p then preMax[q] ≥ R_sorted[p+1] ≥ R_p. Fine, let's just implement:

yes_for_p = (p > 0 and preMax[p-1] >= R_p) or (preMax[q] > R_p) or (p+1 <= q and R_sorted[p+1] >= R_p)

Hmm, actually simpler: just compute maxR excluding p over [0..q] directly as: candidates: preMax[p-1] and max over [p+1..q]. For max over [p+1..q], since these are same group sorted desc, it's R_sorted[p+1] if p+1 ≤ q. So:

best = -inf; if p>0: best = max(best, preMax[p-1]); if p+1<=q: best = max(best, R_sorted[p+1]). Then check best >= R_p.

That's clean and O(1) per element after O(M log M) sorting and preMax. 

Hmm, but actually there's an even simpler approach for the whole problem: since the answer is at most 3, maybe we can find simpler checks for K=2 by considering only a few candidate intervals. But the above is fine.

Actually hold on. Let me reconsider check2b: we need i ≠ j with I_j ⊆ I_i. My check above finds, for each j, whether ∃ i≠j with L_i ≤ L_j and R_i ≥ R_j. ✓.

Check2c: ∃ i≠j with I_i ∪ I_j = [1,N] as a contiguous union. Conditions: min(L_i, L_j) = 1, max(R_i, R_j) = N, and max(L_i,L_j) ≤ min(R_i,R_j) + 1.

Hmm, actually do we need contiguity? The union must equal [1,N] exactly (cover all positions). Yes we need contiguity: if there's a gap, positions in the gap uncovered.

So: we need one interval with L = 1 and another with R = N (or the same, but that's the K=1 case; here i≠j). Let's say interval a has L=1 (or both...). Cases:
- If ∃ a with L_a = 1 and ∃ b ≠ a with R_b = N: then check contiguity: L_b ≤ R_a + 1? Hmm, we need max(L_a,L_b) ≤ min(R_a,R_b)+1 → max(1, L_b) = L_b ≤ min(R_a, N) + 1 = R_a + 1 (assuming R_a ≤ N ✓). So condition: L_b ≤ R_a + 1.
- Also possible: ∃ a with L_a = 1 and R_a = N? Then K=1 anyway.
- Or both conditions from the same interval: a = [1, N] → K=1.

So more carefully: we need pair (i,j), i≠j, with I_i ∪ I_j = [1,N]. Let's enumerate: WLOG L_i ≤ L_j. Then need L_i = 1 and R_j = N and L_j ≤ R_i + 1.

So: for each pair with i having L=1 and j having R=N, i≠j, check L_j ≤ R_i + 1.

Implementation: Let A = list of indices with L = 1. Let B = list of indices with R = N. We need i ∈ A, j ∈ B, i ≠ j, with L_j ≤ R_i + 1. Hmm. For simplicity: we want to find whether exists. Let's consider: take i ∈ A maximizing R_i (call i*). And take j ∈ B minimizing L_j (call j*). Hmm, but also i≠j constraints and mixed cases.

Simplify: Since M can be large but we only need existence, let's think:
- Case 1: ∃ i ∈ A, j ∈ B, i ≠ j, L_j ≤ R_i + 1.
  Sub-case: |A| ≥ 2 or |B| ≥ 2 or (|A| ≥ 1 and |B| ≥ 1 with A ≠ B sets...).

Let me just handle: For each i ∈ A, we want ∃ j ∈ B, j ≠ i, with L_j ≤ R_i + 1. The minimal L_j over B: let jmin = argmin L over B, with value lm. If jmin ≠ i, then condition L_j ≤ R_i + 1 becomes lm ≤ R_i + 1 → check. If jmin == i, then we need the second-min L over B: l2 ≤ R_i + 1. Similarly symmetric.

So: compute the two smallest L values among B (with indices), and for each i ∈ A check whether (smallest L in B not from index i) ≤ R_i + 1. Also symmetric case where i must be chosen: hmm, actually we also should consider swapping roles: the pair (i,j) — I set i ∈ A (L=1) and j ∈ B (R=N). If a valid pair exists, then with i ∈ A and j ∈ B (i≠j) it's covered by the above (just take i as the one with L=1). Unless both i and j are in A and in B... then we can pick either. Hmm, but the check "for each i ∈ A, ∃ j ∈ B, j ≠ i, L_j ≤ R_i + 1" — is that complete? Suppose the valid pair is (i,j) with L_i ≤ L_j: then L_i = 1 so i ∈ A, R_j = N so j ∈ B, i ≠ j, and L_j ≤ R_i + 1. So yes, the check "∃ i ∈ A, j ∈ B, i≠j, L_j ≤ R_i+1" is complete... but we also need L_i ≤ L_j? No! Wait: I derived WLOG L_i ≤ L_j → L_i = 1, R_j = N, and contiguity max(L_i,L_j) ≤ min(R_i,R_j)+1. If L_i ≤ L_j: contiguity is L_j ≤ min(R_i, R_j) + 1 = R_i + 1 (since R_i ≤ N = R_j... hmm, min(R_i,R_j) — R_j = N and R_i ≤ N, so min = R_i). So contiguity: L_j ≤ R_i + 1 ✓. If instead L_j < L_i, then L_j = 1, R_i = N, contiguity: L_i ≤ R_j + 1 = N+1 always true. So it's symmetric-ish. The general condition for pair (i,j): (L_i = 1 or L_j = 1) and (R_i = N or R_j = N) and max(L) ≤ min(R)+1.

So checking "∃ i ∈ A, j ∈ B, i ≠ j, L_j ≤ R_i + 1" covers: if the pair has L_i ≤ L_j then i ∈ A, j ∈ B and L_j ≤ R_i + 1 ✓ found by our check. If L_j < L_i then L_j = 1 (j ∈ A) and R_i = N (i ∈ B), and contiguity L_i ≤ R_j + 1 = 2 — this is a special case where the "L=1" interval also has small R... Our check: for i' ∈ A (i.e., i' = j) and j' ∈ B (j' = i): need L_{i} ≤ R_{j} + 1 = 1 + 1 = 2 ✓ which matches. So our check with roles (i'=j ∈ A, j'=i ∈ B) covers it. 

So the check is: ∃ i ∈ A, j ∈ B with i ≠ j and L_j ≤ R_i + 1. To check efficiently: for each i ∈ A, find min L_j over B\{i}: if |B| ≥ 2, take the two smallest; if |B| == 1, then B = {j0}: if j0 ≠ i use L_{j0}, else skip. Similarly, hmm, but also we should handle: maybe better to iterate over the smaller list. |A| and |B| can both be up to M. Iterating over A with O(1) per element (using precomputed two smallest L in B) is O(M). Fine.

Similarly for other checks. OK.

Now, similarly, I realize we should double check the K=3 answer's construction and also make sure that when K=3 is the answer we output a valid assignment. Also, when K=3 via a=1,b=2: i = argmax L, j = argmin R, k = third distinct index. Types: i→2, j→2, k→1, others 0. Let me double check coverage: T_B = I_i ∩ I_j = [maxL, minR] = T_all. U(A) = I_k ⊇ T_all ✓. So all covered ✓.

Wait, but I should double check the case i = j: then I_i ∩ I_j = I_i = [maxL, minR]?? If i is both argmax L and argmin R, then I_i = [maxL, minR] = T_all. And we pick j = any other index, k = a third index. T_B = I_i ∩ I_j = I_i ∩ I_j. Since I_i ⊆ I_j (because L_j ≤ maxL = L_i and R_i = minR ≤ R_j), T_B = I_i = T_all ⊆ I_k ✓. 

So construction: 
- i = index of max L (first found), j = index of min R (first found).
- if i == j: pick j = first index ≠ i; pick k = first index ≠ i and ≠ j.
- else: k = first index ≠ i, j.
Then assign op[i]=2, op[j]=2, op[k]=1.

Now let's also double-check the K=2 checks are complete. And K=1.

Hmm, wait. I want to reconsider: are there additional K=2 possibilities I'm missing? a+b = 2: (a=0,b=2), (a=1,b=1), (a=2,b=0). 
- (0,2): T_B = ∅ → two disjoint intervals ✓ (check2a).
- (1,1): T_B = I_j ⊆ U(A) = I_i → I_j ⊆ I_i, i≠j ✓ (check2b).
- (2,0): U(A) = [1,N] with 2 intervals ✓ (check2c).
Complete ✓.

And K=1: (a=0,b=1): T_B = I_i = ∅ impossible. (a=1,b=0): I_i = [1,N] ✓.

Hmm, and what about K=3 checks — we don't need them since we proved K=3 always feasible when M ≥ 3. But wait — careful! We proved K=3 feasible when M ≥ 3 regardless of the intervals? Let me re-verify: we need i, j, k distinct with I_i ∩ I_j ⊆ I_k. Take i = argmax L, j = argmin R. Then I_i ∩ I_j = [maxL, minR]. If maxL > minR, the intersection is empty → ⊆ I_k trivially ✓. If maxL ≤ minR, then I_i ∩ I_j = [maxL, minR] and every interval contains it ✓. So yes, always feasible with 3 distinct ops when M ≥ 3. 

So the algorithm is:

1. Read input.
2. If any i with L_i == 1 and R_i == N: print 1 and the op string with op_i = 1.
3. Else check K=2 conditions:
   a. check2a: two disjoint intervals.
   b. check2b: containment pair i≠j with I_j ⊆ I_i.
   c. check2c: two intervals union to [1,N].
   If any holds, print 2 with corresponding ops.
4. Else if M ≥ 3: print 3 with construction.
5. Else print -1.

Wait, but for M=2, K=3 is impossible, and K=2 checks would have covered everything. Let's verify M=2 with intervals [1,3],[2,5] (sample 3): K=2 checks: 2a: disjoint? No. 2b: containment? [1,3] ⊆ [2,5]? no; [2,5] ⊆ [1,3]? no. 2c: union [1,3]∪[2,5] = [1,5] = [1,N] ✓ (L=1 exists: interval 1; R=N=5: interval 2; contiguity: max L = 2 ≤ min R + 1 = 3+1 ✓). So K=2 with ops "1 1" ✓ matches sample output.

Sample 1: N=5, intervals [2,4],[3,5],[1,4],[2,5]. K=1: none has L=1,R=5. K=2: 2a disjoint? All contain [3,4], so no. 2b: containment: [2,4] ⊆ [3,5]? no. [3,5] ⊆ [2,4]? no. [1,4] ⊆ [2,5]? no (L=1 < 2). [2,5] ⊆ [1,4]? no (R=5>4). [2,4] ⊆ [1,4] ✓ (L 1 ≤ 2, R 4 ≥ 4 ✓, indices 0 and 2 distinct) → yes! So K=2: A = {2} (op 3 as type 1: [1,4]), B = {0} (op 1 as type 2: [2,4] covered by [1,4] ✓). Output "2 0 1 0" — matches sample exactly! 

Sample 2: K=1 ✓ (interval [1,5]).

Sample 4: N=5, [1,3],[2,4]: K=1 no. K=2: 2a no (intersect). 2b: [1,3]⊆[2,4]? no. [2,4]⊆[1,3]? no. 2c: union = [1,4] ≠ [1,5]. So no. M=2 < 3 → -1 ✓.

The algorithm works on samples.

Now let's be careful about edge cases:
- N=1: then interval must be [1,1] = [1,N] for any op. So K=1 always (if M ≥ 1). Our check: L_i == 1 and R_i == N == 1 → yes since L_i ≥ 1 and R_i ≤ N=1 → L_i = R_i = 1 ✓.

- Multiple identical intervals: e.g., two ops both [1,N]: K=1 ✓.

Now let me reconsider performance: M up to 2*10^5, N up to 10^6. Reading input fast: use sys.stdin.buffer.read().split(). Output: a string of M characters.

Let me now write the checks:

check2a (two disjoint intervals): Sort intervals by R ascending. Keep track of min L among processed. For each interval (in order of R asc), if minL_so_far > R_current → disjoint pair (since that earlier interval has R_prev ≤ R_current < minL ≤ L of it → R_prev < L → disjoint). Yes: earlier interval [L', R'] with R' ≤ R_cur and L' > R_cur → disjoint ✓. Actually we need R' < L_cur: R' ≤ R_cur < L' ✓ disjoint. Conversely if two disjoint intervals exist, say [a,b], [c,d] with b < c: sorted by R, the one with R=b comes first (or ties broken arbitrarily but R=b < d so it comes first), and minL ≤ a... hmm, we need minL_so_far > R_cur where cur = [c,d]: minL ≤ a? We need minL_so_far > b. Since a > b and minL ≤ a... that doesn't give minL > b. Hmm, wait: minL_so_far = min over all earlier intervals of L. We need to detect: exists earlier interval with R' < c (current L). Let me redo: sort by L ascending; keep min R seen so far; for each interval with L_cur: if minR_so_far < L_cur → the earlier interval [L', R'] with R' < L_cur ≤ L_cur → disjoint ✓. Conversely, if two disjoint intervals [a,b],[c,d] with b < c exist, then when processing the one with L = c (or larger L), the one with R = b was processed earlier (since a < c) → minR_so_far ≤ b < c ✓ detected. 

check2b: as described (sorted by L asc, R desc; prefix max R; group logic).

Actually, hmm, let me reconsider check2b with a simpler method: We want ∃ i ≠ j: L_i ≤ L_j and R_i ≥ R_j.

Alternative simpler method: Consider sorting by L asc, R desc. For each j (at sorted position p), the "best container candidate" is the prefix max R over positions [0..q] excluding p. I described it. Let me simplify by noting: within the sorted order, if there are ties in (L,R) pairs, containment is trivially satisfied. Let me just implement the general approach:

sorted list of (L, R) sorted by L asc, R desc, keeping original indices (not needed).
preMax[t] for t in 0..M-1.
For p in 0..M-1: 
  q = upper bound: last index with L ≤ L_p. Since sorted asc by L, we can compute with bisect_right on the L array... but the array is sorted by (L asc, R desc), so L values are non-decreasing → bisect works. Let me create array Ls = [L for sorted]. q = bisect_right(Ls, L_p) - 1.
  Compute best = max over [0..p-1] and [p+1..q]:
    best = -1
    if p > 0: best = max(best, preMax[p-1])
    if p+1 <= q: best = max(best, R_sorted[p+1])   # since sorted desc in group, R_sorted[p+1] is max of [p+1..q]
    if best >= R_p: found.

Hmm, careful: is R_sorted[p+1] the max over [p+1..q]? Positions p+1..q all have L = L_p (as argued) and within the group sorted by R desc → yes, R_sorted[p+1] is the max of the rest of the group after p. But positions in [p+1..q] — q is the last with L ≤ L_p, so all of [p+1..q] have L = L_p ✓.

OK. Alternatively simpler implementation: I'll compute for each p, maxR_before_group_start (prefix max up to before the group) and handle group ties.

Actually, here's an even simpler equivalent: containment exists ⟺ ∃ j such that (L_j ≥ minL of some other...)... hmm. Let me think about it as: ∃ i≠j: I_j ⊆ I_i. 

Equivalent: Let's sort by L asc, R desc. Process in this order, maintain bestR = max R among strictly-earlier positions (positions before the current group). For position p in group G: 
- If p is not the first in G → then the first element of G has L = L_p ≤ L_p ✓ and R ≥ R_p ✓, and index differs → containment found.
- If p is the first in G → need bestR (max R among earlier groups) ≥ R_p.

That's simpler! Because within a group, the first element has the max R. So:
- For each group (same L): if group size ≥ 2 → containment exists (the second element is contained in the first: same L, R ≤ → yes L_i ≤ L_j ✓, R_i ≥ R_j ✓). 
- For the first element of each group: check if max R over previous groups ≥ R_p.

Wait, but careful: if group size ≥ 2, containment holds. So the answer is "yes" immediately. So the only interesting case is when all L values are distinct! Then for each p: check if max R over positions [0..p-1] ≥ R_p.

So: if any two intervals have the same L → check2b is true. Otherwise, sort by L, prefix max R, check if any R_p ≤ preMax[p-1].

Even simpler: check2b is true ⟺ ∃ p ≥ 1 with R_sorted[p] ≤ preMax[p-1] OR duplicate L exists.

Hmm, let's double check: if all L distinct and sorted by L asc: containment exists ⟺ ∃ p, ∃ i<p with R_i ≥ R_p. That's ⟺ ∃ p: preMax[p-1] ≥ R_p. Yes ✓. And duplicates in L: if two intervals share L, then the one with smaller (or equal) R is contained in the other ✓.

Great, simple.

check2c: ∃ i≠j with I_i ∪ I_j = [1,N] contiguous. As analyzed: need (min L = 1) and (max R = N) and contiguity. Let's think of a simpler check: Let's define set A = {i : L_i = 1}, B = {j : R_j = N}. Note A and B could overlap. We need i ∈ A, j ∈ B, i ≠ j, with the union contiguous.

Hmm, let's think about it more cleanly: we need two ops covering [1,N]: i.e., positions 1 and N covered, and no gap. Approach: 
- Let's consider candidates: we need one interval containing 1... Actually let's do this: For the pair, either one interval is [1, x] type (L=1) and the other covers the rest.

Approach: Let's take the interval i with L_i = 1 having maximum R_i (call R1max). And the interval j with R_j = N having minimum L_j (call L2min). Then check all combos:
  - If there's i ∈ A with R_i > L2min - 1... 

Hmm, let me think again but more carefully to avoid bugs. The condition for pair (i,j) to cover [1,N]: min(L_i,L_j)=1, max(R_i,R_j)=N, and the intervals overlap or are adjacent.

Simplest robust approach: Since M ≤ 2*10^5, and we need existence of a pair — we can consider: 

Let m = index with min L (if min L > 1 → no pair possible since position 1 uncovered). Let n = index with max R (if max R < N → impossible).

Hmm, but the pair must have min L = 1 and max R = N.

Case: ∃ i with L_i = 1 and R_i = N → K=1 (already handled, but if we're here it doesn't exist).

So all intervals with L=1 have R < N, and all with R=N have L > 1.

We need i with L_i = 1 and j with R_j = N, i ≠ j, and contiguous union: since L_i = 1 ≤ L_j and R_j = N ≥ R_i, contiguity ⟺ L_j ≤ R_i + 1.

So: we need to check ∃ i ∈ A (L=1), j ∈ B (R=N), i≠j, L_j ≤ R_i + 1.

Implementation: 
- If A and B are disjoint nonempty sets: for each i ∈ A, we need min{L_j : j ∈ B} (excluding i, but i ∉ B so no exclusion) ≤ R_i + 1. So just compute minL_B and check if ∃ i ∈ A with minL_B ≤ R_i + 1, i.e., max_{i∈A} R_i ≥ minL_B - 1. 
- If A ∩ B ≠ ∅: then for i ∈ A ∩ B... careful, we need i ∈ A, j ∈ B, i ≠ j. Hmm, more complex. Let's handle generally: compute for each i ∈ A the value minL_B_excl_i = min L over B \ {i}. If |B| ≥ 2, use the two smallest. If |B| == 1, then only if i ≠ the single element.

Let me implement generally: 
  - Let sorted smallest two (L, idx) in B: (l1, i1), (l2, i2) with l1 ≤ l2 (if |B| ≥ 2).
  - For each i ∈ A: candidate j = i1 if i1 ≠ i else i2. Then check L_j ≤ R_i + 1. Also we should consider: maybe using i1 when i1 ≠ i is best; yes since we want min L_j.
  - If |B| == 1: for each i ∈ A with i ≠ i1: check L_{i1} ≤ R_i + 1.
  
Hmm, also symmetric consideration: what if the best pairing uses j ∈ A and i ∈ B (roles swapped)? As discussed, our check with (i ∈ A, j ∈ B) covers all valid pairs: given a valid pair (a, b) with min(L_a,L_b) = 1 and max(R_a,R_b) = N: if L_a = 1 → i = a ∈ A, j = b ∈ B, and we need L_b ≤ R_a + 1 which holds ✓, and a ≠ b ✓. If L_b = 1 (and L_a > 1) → then R_a = N (since max R = N and... hmm, max(R_a,R_b) = N; if R_b = N too then R_a < N, fine). Let's see: if L_b = 1 and L_a > 1: then i = b ∈ A, j = a ∈ B (need R_a = N: since max(R_a, R_b) = N and R_b ≤ N; if R_b = N then both have R = N, so R_a = N ✓; if R_a = N ✓). And contiguity: L_a ≤ R_b + 1 = 2, which is the contiguity condition (max L = L_a ≤ min R + 1 = min(R_a, R_b) + 1 = R_b + 1 if R_b ≤ R_a). Hmm, careful: contiguity condition is max(L_a,L_b) ≤ min(R_a,R_b)+1. With L_b = 1 < L_a: max = L_a; min(R) = min(R_a, R_b). Our check condition would be L_a ≤ R_b + 1. But the actual condition is L_a ≤ min(R_a,R_b) + 1 which could be stricter if R_a < R_b. Hmm! So my check might give a false positive in that case.

Let me re-examine: the check "∃ i ∈ A, j ∈ B, i≠j, L_j ≤ R_i + 1" — is it sound? Take i ∈ A (L_i = 1), j ∈ B (R_j = N). Then min(L_i,L_j) = 1 ✓, max(R_i,R_j) = N ✓. Contiguity: need max(1, L_j) ≤ min(R_i, N) + 1 ⟺ L_j ≤ R_i + 1 (since L_j ≥ 1, R_i ≤ N). ✓ So the check is sound: if L_j ≤ R_i + 1 then the union is contiguous and equals [1,N] ✓. 

And completeness: given valid pair (a,b): min L = 1, max R = N, contiguous. If a is the one with L=1: then i=a ∈ A, j=b ∈ B, i≠j, contiguity gives max(L_a,L_b) = L_b ≤ min(R_a,R_b)+1 ≤ R_a + 1 ✓ → check finds it (since our check would test i=a against the min-L-in-B, which is ≤ L_b, hmm — our check tests L_{jmin} ≤ R_i + 1 where jmin = argmin L over B. Since L_{jmin} ≤ L_b ≤ R_a + 1 ✓, and jmin ≠ a (as a ∈ A, and... hmm, is jmin ≠ a guaranteed? a ∈ A and a ∈ B? If a ∈ B too, then jmin could be a itself!). Hmm. Let's handle: if a ∈ A ∩ B, then... Let's think: if a ∈ A ∩ B and also b. Then L_a = 1, R_a = N → a is [1,N] → K=1 case, already excluded. So under our assumption (no [1,N] interval), A ∩ B = ∅! Because i ∈ A ∩ B means L_i = 1 and R_i = N → [1,N] interval → excluded by the K=1 check. 

So under the assumption that we reach check2c (no interval equals [1,N]), A ∩ B = ∅, so jmin ≠ i for all i ∈ A ✓. So the check simplifies: minL_B ≤ max_{i∈A} R_i + 1 → ∃ i ∈ A with minL_B ≤ R_i + 1 ⟺ minL_B - 1 ≤ maxR_A.

Let me double check completeness in the swapped scenario: valid pair (a,b) with L_b = 1, L_a > 1, R_a = N (must have; since max R = N). Then b ∈ A, a ∈ B, and A∩B = ∅ ✓. Contiguity: max(L_a, L_b) = L_a ≤ min(R_a, R_b) + 1 ≤ R_b + 1. So minL_B ≤ L_a ≤ R_b + 1 → minL_B - 1 ≤ R_b ≤ maxR_A ✓ detected. ✓.

So check2c: A nonempty (min L = 1), B nonempty (max R = N), A ∩ B = ∅ (guaranteed by prior check), and min{L_j : j ∈ B} - 1 ≤ max{R_i : i ∈ A}. Then construct: i = argmax R over A, j = argmin L over B → ops: both type 1, i≠j.

Hmm wait, but we need to double check: is max_{i∈A} R_i achieved by some i and is i ≠ jmin? Since A ∩ B = ∅ ✓ yes.

Great.

And check2b construction: find i, j distinct with I_j ⊆ I_i → ops: i type 1, j type 2, others 0. Let's verify: T_B = I_j ⊆ I_i = U(A) ✓.

check2a construction: two disjoint intervals i, j → both type 2.

check1: op i type 1 where [L_i,R_i] = [1,N].

Now let me also think: is there any subtlety about N and coverage when, e.g., A covers [1,N] but with more than 2 intervals... that's the K=3 a=0 case which we don't need (we proved K=3 always feasible when M≥3 via a=1,b=2).

Hmm hold on, wait. Let me re-examine the claim "K ≤ 3 whenever M ≥ 3" once more, since it's crucial. The construction: i = argmax L, j = argmin R, k = third distinct index. Assign: op_i = 2, op_j = 2, op_k = 1.

Coverage: For any position p: if p ∈ I_k, then op_k (type 1) covers it ✓. If p ∉ I_k: need some type-2 op not containing p. Type-2 ops are i and j. p ∉ I_k... hmm, we need p ∉ I_i or p ∉ I_j, i.e., p ∉ I_i ∩ I_j = T_all-ish. So we need: for all p ∉ I_k, p ∉ I_i ∩ I_j. I.e., I_i ∩ I_j ⊆ I_k. As established: I_i ∩ I_j = [max L, min R] (if nonempty) = T_all ⊆ I_k ✓ (since L_k ≤ maxL and R_k ≥ minR). ✓ 

But wait, we need i, j, k distinct. If argmax L and argmin R are the same index i, then choose j = any other index and k = another. Then I_i ∩ I_j: I_i = [maxL, minR]. Since I_i ⊆ I_j? L_j ≤ maxL ✓ (maxL is max), R_j ≥ minR ✓ (minR is min) → I_i ⊆ I_j → I_i ∩ I_j = I_i = [maxL, minR] = T_all ⊆ I_k ✓. Good.

But hold on — with M ≥ 3 we need 3 distinct indices ✓.

Great. So the answer is at most 3 when M ≥ 3. 

Hmm, but wait. What if M ≥ 3 but... let me reconsider whether the answer could be -1 with M ≥ 3. From the above, no: always feasible. Let me sanity check with a random example: N=10, M=3, intervals [1,1], [2,2], [3,3]. Then maxL = 3 (idx 2), minR = 1 (idx 0). i=2, j=0, k=1. Ops: op3 = 2 (interval [3,3] → sets everything except 3 to 1), op1 = 2 (interval [1,1] → sets everything except 1), op2 = 1 (interval [2,2] → sets 2). Result: position 1: set by op2 (since 1 ∉ [3,3] ✓). Position 2: set by op2? [3,3] doesn't contain 2 → yes ✓. Position 3: set by op1 ✓ ([1,1] doesn't contain 3). All covered ✓. Cost 3 ✓.

But is 2 possible here? check2a: disjoint intervals exist ([1,1] and [2,2] disjoint) → yes → K=2! With ops 1 and 2 as type 2: [1,1] complement = [2,10], [2,2] complement = [1,1]∪[3,10] → union = [1,10] ✓. Good, so K=2 detected first.

OK so the algorithm is solid. Now, let me also consider: maybe I should double check the K=2 conditions are complete by brute force mentally on a small tricky case... Let's think of a case where K=2 is achievable only via (a=0,b=2) — two disjoint intervals ✓ handled. Only via (1,1) — containment ✓ handled. Only via (2,0) — two intervals covering [1,N] ✓ handled.

Alright. But hmm, wait. What about K=2 with (a=1,b=1) where the type-1 op covers I_j and the type-2 op is j — we need I_j ⊆ I_i. ✓. Right.

Let me now also double check the (a=0,b=2) check: two intervals with empty intersection ⟺ disjoint. With closed integer intervals [L_i,R_i] and [L_j,R_j], empty intersection ⟺ R_i < L_j or R_j < L_i ✓.

Now, implementation details:

Reading input: N, M, then M pairs. Use sys.stdin.buffer.read().split(). For M = 2*10^5 that's fine.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m; R = [0]*m
    idx = 2
    for i in range(m):
        L[i] = int(data[idx]); R[i] = int(data[idx+1]); idx += 2
    
    # K=1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops = ['0']*m
            ops[i] = '1'
            sys.stdout.write("1\n" + "".join(ops) + "\n")
            return
    
    # K=2 checks
    # check2a: two disjoint intervals
    # sort by L asc, keep min R
    order = sorted(range(m), key=lambda i: (L[i], R[i]))
    minR = float('inf')
    for i in order:
        if minR < L[i]:
            # disjoint pair found: earlier index (in order) with R = minR < L[i]
            # need to remember argmin
            ...
```

Hmm, I need the indices for construction. Let me track the argmin R as I scan.

Let me restructure: 

check2a: iterate over intervals sorted by L asc, tracking (minR, argminR). For each current interval i: if minR < L[i] → pair (argminR, i) works.

check2b: duplicates in L, or prefix-max condition. Let's compute:
- sorted order by (L asc, R desc).
- If any two consecutive have equal L → containment pair (first, second) exists: I_second ⊆ I_first ✓ (L equal, R_second ≤ R_first).
- Else all L distinct: iterate, maintain preMaxR; if R[i] ≤ preMaxR → containment (argmax, i).

Actually let's unify: iterate over sorted order (L asc, R desc), maintaining preMaxR and argmax; for each i: if preMaxR ≥ R[i] → containment found (argmax, i). Also handle equal L: with sorting by R desc within equal L, if L equal and R equal or less → the later one is contained in the earlier → and since preMaxR would be ≥ R[i] (the earlier one in same L is in the prefix) ✓. So actually just the prefix-max check handles equal L automatically! Because sorted by (L asc, R desc): for position p, preMaxR includes all positions < p, which include same-L earlier positions with R ≥ R_p ✓. So the simple check "∃ p ≥ 1: R_sorted[p] ≤ preMax[p-1]" covers everything. 

So check2b: sort by (L asc, R desc); iterate; if current R ≤ running max R of previous → found containment (argmax_prev, current).

check2c: as described: A = {i : L_i = 1}, B = {i : R_i = n}; if both nonempty and (they're disjoint given K=1 check failed): compute minL over B and maxR over A; if minL_B ≤ maxR_A + 1 → found.

Hmm, wait: A ∩ B = ∅ guaranteed? A ∩ B ≠ ∅ means ∃ i with L_i=1, R_i=n → that's the K=1 case which we already returned. So yes, if we reach here, A ∩ B = ∅ ✓.

But careful: the check "minL_B ≤ maxR_A + 1" gives us i = argmax R in A and j = argmin L in B, i ≠ j ✓ since A∩B = ∅.

Then output ops: i → '1', j → '1', rest '0'.

Let me double check the coverage: U(A) = I_i ∪ I_j = [1, N] ✓ as computed.

Now, one more consideration: is the answer 2 in these cases minimal? Yes since 1 is impossible (we checked).

Then K=3: if m ≥ 3 → construct as described. Else → -1.

Wait, but hold on: if m ≥ 3 we always output 3. But should we double-check that K=3 checks... we don't need; we know 3 is achievable and 1,2 are impossible (we checked). ✓

Hmm, but wait: what if m ≥ 3 and the K=2 checks all fail — output 3 with construction. ✓

Let me now think about whether the K=2 checks might have false negatives due to my simplifications. Let me re-derive check2b once more: need ∃ i≠j: L_i ≤ L_j and R_i ≥ R_j. Sorted by L asc, R desc: for j at position p, the best candidate i is the one with max R among positions < p (all have L ≤ L_j... hmm, positions < p have L ≤ L_p = L_j ✓). And positions > p with L ≤ L_j: none (since L ≥ L_p and sorted... positions > p have L ≥ L_p; those with L = L_p have R ≤ R_p; they'd give containment only if R ≥ R_p i.e. R = R_p → but then the earlier one at position p-1... hmm, if positions p-1 and p have same L and same R, then preMax[p-1] ≥ R_p ✓ detected. So all cases covered by prefix check ✓.)

Actually more carefully: we want to detect existence. If ∃ i≠j with L_i ≤ L_j, R_i ≥ R_j: consider the sorted positions of i and j. If pos(i) < pos(j) → preMax[pos(j)-1] ≥ R_i ≥ R_j → detected at j. If pos(i) > pos(j): then L_i ≥ L_j (sorted) and L_i ≤ L_j → L_i = L_j; R_i ≤ R_j (within group desc) and R_i ≥ R_j → R_i = R_j. Then at position pos(i): preMax[pos(i)-1] ≥ R_j = R_i → detected ✓ (preMax includes pos(j) < pos(i)). Good.

So check2b detection is: ∃ p ≥ 1 with R_sorted[p] ≤ preMax[p-1].

Now let's write the final code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:2+2*m:2]))
    
    # K = 1
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            out = ['0']*m
            out[i] = '1'
            print(1)
            print(''.join(out))
            return
    
    # check 2c: two intervals union = [1,n]
    # A: L=1, B: R=n
    bestA = -1  # max R among L==1
    minB = None # min L among R==n
    for i in range(m):
        if Ls[i] == 1:
            if Rs[i] > bestA:
                bestA = Rs[i]
        if Rs[i] == n:
            if minB is None or Ls[i] < minB:
                minB = Ls[i]
    if bestA >= 0 and minB is not None and minB <= bestA + 1:
        # find indices
        ia = None; ib = None
        for i in range(m):
            if Ls[i] == 1 and (ia is None or Rs[i] > Rs[ia]):
                ia = i
        for j in range(m):
            if Rs[j] == n and (ib is None or Ls[j] < Ls[ib]):
                ib = j
        # ia != ib guaranteed? 
        out = ['0']*m
        out[ia] = '1'
        out[ib] = '1'
        print(2)
        print(''.join(out))
        return
```

Hmm, careful: ia ≠ ib. Since A ∩ B = ∅ (as no [1,n] interval), ia ∈ A and ib ∈ B, so ia ≠ ib ✓. But if the code picks ia with max R in A and ib with min L in B, they're from disjoint sets ✓.

Hmm, but wait: what if bestA was computed as Rs[i] where Ls[i]==1 and simultaneously Rs[i]==n? That would mean I_i = [1,n] → K=1 case, already returned. So it can't happen here ✓.

Next, check 2b (containment):

```python
    # check 2b
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    found = None
    for p in order:
        if maxR >= Rs[p]:
            found = (argmax, p)
            break
        if Rs[p] > maxR:
            maxR = Rs[p]; argmax = p
    if found:
        i, j = found   # I_j contained in I_i
        out = ['0']*m
        out[i] = '1'
        out[j] = '2'
        print(2)
        print(''.join(out))
        return
```

Wait: careful with the check `if maxR >= Rs[p]` at p=0 where maxR = -1 and Rs[p] ≥ 1 → false ✓.

And for the containment: I_j ⊆ I_i requires L_i ≤ L_j (✓ since sorted by L asc, i comes before j) and R_i ≥ R_j (✓ by maxR ≥ Rs[p]). And i ≠ j ✓.

Next, check 2a (disjoint):

```python
    # check 2a: two disjoint intervals
    order2 = sorted(range(m), key=lambda i: (Ls[i], Rs[i]))
    minR = n+10; argmin = -1
    found2 = None
    for p in order2:
        if minR < Ls[p]:
            found2 = (argmin, p)
            break
        if Rs[p] < minR:
            minR = Rs[p]; argmin = p
    if found2:
        i, j = found2
        out = ['0']*m
        out[i] = '2'
        out[j] = '2'
        print(2)
        print(''.join(out))
        return
```

Here: interval argmin has R = minR < L_p → disjoint from [L_p, R_p] ✓ (R_argmin < L_p means the intervals don't intersect ✓).

Then K=3:

```python
    if m >= 3:
        # i = argmax L, j = argmin R, k = third
        imax = max(range(m), key=lambda i: Ls[i])
        jmin = min(range(m), key=lambda i: Rs[i])
        if imax == jmin:
            # pick j = first index != imax, k = first != imax, j
            j = 0 if imax != 0 else 1
            k = 1 if j != 1 else 2
            # careful
        else:
            j = jmin
            # k = first index not in {imax, j}
            k = 0
            for t in range(m):
                if t != imax and t != j:
                    k = t; break
        out = ['0']*m
        out[imax] = '2'
        out[j] = '2'
        out[k] = '1'
        print(3)
        print(''.join(out))
        return
    print(-1)
```

Hmm, the imax == jmin case: j = any index ≠ imax; k = any index ≠ imax, ≠ j. With m ≥ 3 ✓.

Let me double check this construction again for the imax == jmin case: op imax type 2 (interval [maxL, minR] = I_imax), op j type 2 (interval I_j ⊇ I_imax), op k type 1 (I_k ⊇ [maxL, minR] = I_imax = intersection). Coverage: T_B = I_imax ∩ I_j = I_imax ⊆ I_k = U(A) ✓.

And in the imax ≠ jmin case: T_B = I_imax ∩ I_jmin = [maxL, minR] ⊆ I_k ✓.

Good.

Hmm, now let me reconsider the overall correctness once more, particularly the claim that we never need more than 3 ops. I want to brute-force verify on small cases mentally... Actually, let me reason once more about the complete characterization of the minimum:

min cost = min over disjoint (A, B) of |A| + |B| s.t. (B = ∅ → U(A)=[1,N]) or (B ≠ ∅ → T_B ⊆ U(A)).

We enumerate K = 1, 2, 3 and check feasibility. For K ≥ 4 we don't need to check because K ≤ 3 always when feasible... wait, no! We showed K ≤ 3 when M ≥ 3 (feasible), and when M ≤ 2, K ≤ 2 (since a+b ≤ M ≤ 2). So if feasible, K ≤ 3 ✓. And our checks for K=1,2 are complete. And if K=1,2 checks fail and M ≥ 3, K=3 ✓ (we have an explicit construction). If M ≤ 2 and checks fail → infeasible → -1 ✓. 

Wait, for M = 2, is it possible that K=2 is achievable but our checks fail? Our K=2 checks are complete for any M ✓. And for M=1, K=1 check complete ✓.

Hmm, but one more: for M = 2, could K = 2 be achievable via (a=1,b=1) etc. — yes covered. Could K=2 be achievable but not detected? Our three checks are exhaustive for K=2 ✓.

Let me now double check the completeness of check2c more rigorously with an example: N=5, intervals [1,2] and [3,5]. A = {[1,2]} (L=1), B = {[3,5]} (R=5). bestA = 2, minB = 3. Check: 3 ≤ 2+1 = 3 ✓ → ops "1 1": [1,2] ∪ [3,5] = [1,5] ✓.

Another: N=5, intervals [1,2] and [4,5]: A = [1,2] (bestA=2), B = [4,5] (minB=4). Check: 4 ≤ 3? No → not detected ✓ (correct, since [1,2]∪[4,5] misses 3).

Another: N=5, intervals [1,3], [2,5], [3,3]: K=1? no. check2c: A = {[1,3]} bestA=3; B = {[2,5]} minB=2; 2 ≤ 4 ✓ → K=2 with ops 1 and 2 type 1: [1,3]∪[2,5]=[1,5] ✓.

Another test: check2b with duplicates: intervals [2,4],[2,3]: sorted by (L asc, R desc): [2,4] then [2,3]. p=1: maxR=4 ≥ 3 ✓ → containment (argmax=idx of [2,4], j = [2,3]) → ops: [2,4]→1, [2,3]→2. Check: T_B = [2,3] ⊆ [2,4] ✓. Coverage: op type1 [2,4] covers 2,3,4; op type2 [2,3] covers 1,5. All ✓. Cost 2 ✓. Could it be 1? No. ✓

Now let's think about a potential subtlety: in check2b, we need i ≠ j but what if the "containment" is between an interval and itself? No, we ensure positions differ ✓.

Let me also think about the scenario where check2a finds a pair but... it's fine.

Now let me think about efficiency: M up to 2*10^5. Sorting twice: fine. The loops: fine. In Python, sorting 2*10^5 with a key lambda is OK (~0.5s maybe). Let's optimize by sorting tuples directly: build a list of (L, -R) or use sorted with key. Alternative: create arrays and use sorted(zip(...)). Let's do:

```python
pairs = sorted(zip(Ls, Rs))  # by L asc, R asc
```
For check2b I want (L asc, R desc): `sorted(zip(Ls, Rs), key=lambda t: (t[0], -t[1]))` or simply `sorted(zip(Ls, [-r for r in Rs]))`.

But I need original indices for output. Hmm, but actually — do I need the original indices? For construction, I need to output which op gets which type, so yes I need indices.

Alternative: avoid indices by working with (L, R, index) tuples.

Let me restructure to build a list of tuples (L_i, R_i, i) and sort as needed.

Actually, for check2a and check2b, I can do it in one pass or two passes. Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = [0]*m; Rs = [0]*m
    pos = 2
    for i in range(m):
        Ls[i] = int(data[pos]); Rs[i] = int(data[pos+1]); pos += 2
```

For speed, better: 
```python
    it = data[2:]
    Ls = list(map(int, it[0::2]))
    Rs = list(map(int, it[1::2]))
```
That's fast.

Then:

K=1 check: loop.

Then combined approach for the three K=2 checks. Let me write them as separate passes for clarity.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    nums = data[2:2+2*m]
    Ls = list(map(int, nums[0::2]))
    Rs = list(map(int, nums[1::2]))

    def output(k, ops):
        sys.stdout.write(str(k) + "\n" + ops + "\n")

    # ---- K = 1 ----
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops = ['0']*m
            ops[i] = '1'
            output(1, ''.join(ops))
            return

    # ---- K = 2, case (a=2,b=0): two intervals cover [1,n] ----
    maxR_A = -1; argA = -1
    minL_B = 10**9; argB = -1
    for i in range(m):
        l = Ls[i]; r = Rs[i]
        if l == 1 and r > maxR_A:
            maxR_A = r; argA = i
        if r == n and l < minL_B:
            minL_B = l; argB = i
    if argA >= 0 and argB >= 0 and minL_B <= maxR_A + 1:
        ops = ['0']*m
        ops[argA] = '1'
        ops[argB] = '1'
        output(2, ''.join(ops))
        return

    # ---- K = 2, case (a=1,b=1): I_j subset of I_i, i != j ----
    # sort by L asc, R desc
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    for p in order:
        if maxR >= Rs[p]:
            ops = ['0']*m
            ops[argmax] = '1'
            ops[p] = '2'
            output(2, ''.join(ops))
            return
        if Rs[p] > maxR:
            maxR = Rs[p]; argmax = p

    # ---- K = 2, case (a=0,b=2): two disjoint intervals ----
    order2 = sorted(range(m), key=lambda i: (Ls[i], Rs[i]))
    minR = 10**9; argmin = -1
    for p in order2:
        if minR < Ls[p]:
            ops = ['0']*m
            ops[argmin] = '2'
            ops[p] = '2'
            output(2, ''.join(ops))
            return
        if Rs[p] < minR:
            minR = Rs[p]; argmin = p

    # ---- K = 3 ----
    if m >= 3:
        imax = 0
        for i in range(1, m):
            if Ls[i] > Ls[imax]: imax = i
        jmin = 0
        for i in range(1, m):
            if Rs[i] < Rs[jmin]: jmin = i
        if imax == jmin:
            j = 0 if imax != 0 else 1
            k = 1 if j != 1 else 2
        else:
            j = jmin
            k = -1
            for t in range(m):
                if t != imax and t != j:
                    k = t; break
        ops = ['0']*m
        ops[imax] = '2'
        ops[j] = '2'
        ops[k] = '1'
        output(3, ''.join(ops))
        return

    output(-1, '')
```

Wait, in the K=3 imax==jmin case: j = first index ≠ imax. k = first index ≠ imax and ≠ j. If imax == 0: j = 1, k should be 2 (≠0, ≠1) → my code: j = 1 (since imax == 0), then k = 1 if j != 1 else 2 → j == 1 so k = 2 ✓. If imax != 0: j = 0; k = 1 if j != 1 → j == 0 so k = 1 ✓ (k=1 ≠ imax (≠0) ✓ and ≠ j=0 ✓). Good.

Hmm, one concern about the K=2 case (a=2,b=0) check: I combined the "max R among L=1" and "min L among R=n". But careful: what if the same interval has L=1 and R=n? That's the K=1 case → already returned. So argA ≠ argB in that check? argA has L=1, argB has R=n; if argA == argB then that interval is [1,n] → impossible here ✓.

Now, hmm, wait. I want to reconsider whether the check for case (a=2,b=0) is right when N... let's double check the contiguity condition: intervals I_a = [1, maxR_A] and I_b = [minL_B, n]. Union = [1, n] iff minL_B ≤ maxR_A + 1 ✓ (they overlap or are adjacent). ✓

But is choosing argA = max R among L=1 and argB = min L among R=n optimal? We showed: valid pair exists ⟺ minL_B ≤ maxR_A + 1 (given A∩B=∅). ✓ Because if any pair (a∈A, b∈B) works, then minL_B ≤ L_b ≤ R_a + 1 ≤ maxR_A + 1 ✓. Conversely if minL_B ≤ maxR_A+1 then the pair (argA, argB) works ✓.

Great.

Now let's think about the correctness of check order: we try K=2 with case (2,0) first, then (1,1), then (0,2). Any order is fine as they all give K=2.

Now let me reconsider a subtle point in the (a=1,b=1) check: we need I_j ⊆ I_i where i is the type-1 op and j is the type-2 op. In my loop, when I find `maxR >= Rs[p]`, I set ops[argmax] = '1' (type 1, container) and ops[p] = '2' (type 2, contained). Verify: T_B = I_p ⊆ I_argmax = U(A) ✓. 

Now let me think about performance of `sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))` for m = 2*10^5: fine.

Hmm, but actually, could I combine both sorts? Not necessary.

Let me reconsider: is it possible that the answer is 2 via case (a=1,b=1) but where the containment requires... I think we're fine.

Hmm, wait. Now I realize I should double check the problem statement interpretation once more: "Operation 1: For each integer j with 1 ≤ j ≤ N, if L_i ≤ j ≤ R_i holds, set x_j = 1." Yes, sets [L,R] to 1. "Operation 2: ... if L_i ≤ j ≤ R_i does not hold, set x_j = 1" → sets complement to 1 ✓.

OK. Now, hmm, let me reconsider the case analysis once more. I want to be extra careful about the claim that when B ≠ ∅ the condition is T_B ⊆ U(A). Yes.

But hmm, there's a subtlety: could using more ops ever... no, we're minimizing, and we enumerate all K from 1 to 3 with complete checks for K=1,2, and constructive proof for K=3. ✓

Hmm, but hold on! I want to re-examine the case K=2 check completeness once more, specifically case (a=1, b=1): we need I_j ⊆ I_i. But actually, wait: do we need I_j ⊆ I_i, or is it enough that positions covered... Let me recheck: A = {i} type 1 covers I_i. B = {j} type 2 covers complement of I_j. Union must be [1,N]: I_i ∪ ([1,N] \ I_j) = [1,N] ⟺ [1,N] \ I_j ⊆ I_i ⟺ hmm, the union covers everything iff every position not in I_j is in I_i. Positions in I_j: covered only if in I_i. So the condition is: [1,N] = I_i ∪ (complement of I_j) ⟺ complement of I_j ⊆ I_i AND I_j ⊆ I_i? No wait: I_i ∪ comp(I_j) = [1,N] requires I_j ⊆ I_i ∪ comp(I_j) — always true. Hmm, let me redo: I_i ∪ comp(I_j) = [1,N] ⟺ comp(comp(I_i) ∩ I_j) = [1,N] ⟺ comp(I_i) ∩ I_j = ∅ ⟺ I_j ⊆ I_i ✓. OK yes, condition is I_j ⊆ I_i ✓. Matches the general formula T_B ⊆ U(A) ✓.

Alright. Let me also think: for K=2 case (a=0,b=2): union of complements = [1,N] ⟺ I_i ∩ I_j = ∅ ✓.

Good.

Now let me consider potential pitfalls with N=1: intervals all [1,1] = [1,N] → K=1 detected immediately ✓.

Another pitfall: M=1, interval [1,N] → K=1 ✓. M=1, interval ≠ [1,N] → all checks fail, m < 3 → -1 ✓. Correct? With one op: type 1 covers [L,R] ≠ [1,N] ✗; type 2 covers complement ≠ [1,N] (since L ≤ R) ✗. So -1 ✓.

Another: M=2, intervals [1,2],[3,4], N=4: K=2 case (a=2,b=0): A: L=1 → argA=0 with maxR_A = 2; B: R=4 → argB=1 with minL_B=3; check 3 ≤ 3 ✓ → ops "1 1" ✓.

Another: M=2, intervals [1,2],[3,4], N=5: A: maxR_A=2; B: none (R=5 doesn't exist) → skip. check (1,1): sorted by L asc: [1,2](idx0), [3,4](idx1); p=0: maxR=-1 < 2 → maxR=2, argmax=0; p=1: maxR=2 ≥ 4? No → 2 < 4 → maxR=4. No containment. check (0,2): disjoint: sorted by L: [1,2],[3,4]: p=0: minR=inf; then minR=2; p=1: minR=2 < 3 ✓ → disjoint → ops "2 2": comp([1,2]) = [3,5], comp([3,4]) = [1,2]∪[5,5] → union = [1,5] ✓. 

Now let me reconsider: what about the possibility that answer is 2 but via (a=0,b=2) with the two intervals being disjoint — handled ✓.

Let me now write a brute-force mental test for a tricky case: N=3, M=3, intervals [1,1],[2,2],[3,3]. K=1? No. Case (2,0): A: L=1 → interval [1,1], maxR_A = 1; B: R=3 → [3,3], minL_B = 3; check 3 ≤ 2? No. Case (1,1): sorted by L asc: [1,1],[2,2],[3,3]; prefix max R: p=0: maxR=-1<1 → maxR=1,argmax=0; p=1: 1 ≥ 2? no → maxR=2; p=2: 2 ≥ 3? no. No containment. Case (0,2): disjoint: [1,1] and [2,2] → yes at p=1 (minR=1 < 2) → ops: idx0='2', idx1='2', idx2='0'. Check: comp([1,1]) = [2,3], comp([2,2]) = [1,3] → union [1,3] ✓. Cost 2 ✓ minimal (1 impossible) ✓.

Another tricky: N=3, M=3, intervals [1,2],[2,3],[1,3]? K=1: [1,3] exists → 1 ✓.

Another: N=4, M=3, intervals [1,2],[2,3],[3,4]. K=2 case (2,0): A: L=1: [1,2], maxR_A=2, argA=0. B: R=4: [3,4], minL_B=3, argB=2. Check 3 ≤ 3 ✓ → ops: idx0='1', idx2='1' → [1,2]∪[3,4] = [1,4] ✓ cost 2 ✓.

Another: N=4, M=3, intervals [1,2],[2,3],[2,3]. K=2: case (2,0): maxR_A = 2 (argA=0), minL_B: none (no R=4) → skip. Case (1,1): sorted by (L asc, R desc): [1,2](0), [2,3](1), [2,3](2). p=0: maxR=-1 → maxR=2,argmax=0. p=1: 2 ≥ 3? no → maxR=3, argmax=1. p=2: 3 ≥ 3 ✓ → containment: ops[1]='1', ops[2]='2'. Check: type1 [2,3] covers 2,3; type2 [2,3] covers 1,4 → union [1,4] ✓ cost 2 ✓.

Now a case where the answer is 3: need M ≥ 3, no K=1, no K=2. Let's construct: we need no containment pairs, no disjoint pairs, no two covering [1,N], no [1,N] interval. E.g., N=5, M=3: intervals [1,3],[2,4],[3,5]: all contain... do they pairwise intersect? [1,3]∩[2,4] = [2,3] ✓, [2,4]∩[3,5]=[3,4] ✓, [1,3]∩[3,5]=[3,3] ✓. Containment: none (L: 1,2,3 distinct; R: 3,4,5 → sorted by L: [1,3],[2,4],[3,5] with increasing R → no containment ✓). Two covering [1,5]: [1,3]∪[3,5] = [1,5] ✓! Oops, that covers. So K=2 via case (2,0): A: L=1 → [1,3], maxR_A=3; B: R=5 → [3,5], minL_B=3; check 3 ≤ 4 ✓ → K=2 with ops [1,3]→1, [3,5]→1 ✓.

Let's construct a true 3-answer: need no two intervals covering [1,N], no containment, no disjoint pair. E.g., N=10, intervals [1,5],[3,7],[5,9],[2,6]... hmm let's check disjoint: none (all contain 5?). [1,5],[3,7],[5,9]: pairwise intersect ✓. [2,6] intersects all ✓. Containment: [1,5] vs [2,6]: no. [3,7] vs [2,6]: no. [5,9] vs [2,6]: no. [3,7] vs [5,9]: no. [1,5] vs [3,7]: no. [1,5] vs [5,9]: no. [2,6] vs [3,7]: no. [2,6] vs [5,9]: no. OK no containment. Two covering [1,10]: need max R = 10: none has R=10 → case (2,0) fails. K=1: no. So answer 3.

Our construction: imax = argmax L = index of [5,9] → L=5 (idx 2). jmin = argmin R = index of [1,5] → R=5 (idx 0). imax ≠ jmin. k = first index not in {2, 0} → 1. ops: idx2='2' ([5,9] → covers 1-4, 10), idx0='2' ([1,5] → covers 6-10), idx1='1' ([3,7] → covers 3..7). Union: {1,2,3,4,10} ∪ {6,7,8,9,10} ∪ {3,4,5,6,7} = {1,...,10} ✓. 

Now let's also handle the reading edge: the input may have extra whitespace/newlines; using split() handles it.

Let me finalize the code. One more thought on performance: the loops in Python over 2*10^5 elements are fine.

Also, output: for M = 2*10^5, the string join is fine.

Let me write the final code cleanly:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:3+2*m:2]))

    # K = 1
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops = ['0'] * m
            ops[i] = '1'
            sys.stdout.write("1\n" + "".join(ops) + "\n")
            return

    # K = 2, (a=2, b=0)
    maxR_A = -1; argA = -1
    minL_B = float('inf'); argB = -1
    for i in range(m):
        l = Ls[i]; r = Rs[i]
        if l == 1 and r > maxR_A:
            maxR_A = r; argA = i
        if r == n and l < minL_B:
            minL_B = l; argB = i
    if argA >= 0 and argB >= 0 and minL_B <= maxR_A + 1:
        ops = ['0'] * m
        ops[argA] = '1'
        ops[argB] = '1'
        sys.stdout.write("2\n" + "".join(ops) + "\n")
        return

    # K = 2, (a=1, b=1): containment
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    for p in order:
        if maxR >= Rs[p]:
            ops = ['0'] * m
            ops[argmax] = '1'
            ops[p] = '2'
            sys.stdout.write("2\n" + "".join(ops) + "\n")
            return
        if Rs[p] > maxR:
            maxR = Rs[p]; argmax = p

    # K = 2, (a=0, b=2): disjoint
    order2 = sorted(range(m), key=lambda i: (Ls[i], Rs[i]))
    minR = float('inf'); argmin = -1
    for p in order2:
        if minR < Ls[p]:
            ops = ['0'] * m
            ops[argmin] = '2'
            ops[p] = '2'
            sys.stdout.write("2\n" + "".join(ops) + "\n")
            return
        if Rs[p] < minR:
            minR = Rs[p]; argmin = p

    # K = 3
    if m >= 3:
        imax = max(range(m), key=lambda i: Ls[i])
        jmin = min(range(m), key=lambda i: Rs[i])
        if imax == jmin:
            j = 0 if imax != 0 else 1
            k = 1 if j != 1 else 2
        else:
            j = jmin
            k = -1
            for t in range(m):
                if t != imax and t != j:
                    k = t
                    break
        ops = ['0'] * m
        ops[imax] = '2'
        ops[j] = '2'
        ops[k] = '1'
        sys.stdout.write("3\n" + "".join(ops) + "\n")
        return

    sys.stdout.write("-1\n")

main()
```

Hmm wait, there's an issue with the data slicing: `data[2:2+2*m:2]` gives elements at indices 2, 4, 6, ... which are L values ✓, and `data[3:3+2*m:2]` gives indices 3, 5, 7, ... which are R values ✓. Let me double check: for m=2, data has 6 elements: [N, M, L1, R1, L2, R2]. data[2:6:2] = [data[2], data[4]] = [L1, L2] ✓. data[3:6:2] = [data[3], data[5]] = [R1, R2] ✓. Good.

Now, let me reconsider the case where the answer might be 3 but I should double check the construction handles m ≥ 3 correctly with imax == jmin and m == 3: e.g., imax = jmin = 0: j = 1, k = 2 ✓. imax = jmin = 1: j = 0 (imax != 0 → j=0), k = 1 if j != 1 → j = 0 → k = 1 ✓ (k=1 ≠ imax=1? NO! k = 1 = imax!). Bug! Let me redo: if imax != 0, then j = 0, and k must be ≠ imax and ≠ j = 0. Since imax ≠ 0, k can be 1 if imax ≠ 1... but imax could be 1! Then k = 1 conflicts. Hmm. Let me just write it generically:

```python
    if m >= 3:
        imax = max(range(m), key=lambda i: Ls[i])
        jmin = min(range(m), key=lambda i: Rs[i])
        if imax == jmin:
            jmin = -1  # will pick any other index
        # choose j and k distinct from imax
        used = [False]*m  # too heavy? m up to 2e5, fine but let's do simple loop
        j = -1; k = -1
        for t in range(m):
            if t == imax:
                continue
            if j == -1:
                j = t
            elif k == -1:
                k = t
                break
        if jmin != -1 and jmin != imax:
            j = jmin
            # k must differ from imax and j
            for t in range(m):
                if t != imax and t != j:
                    k = t
                    break
```

Simpler: just always pick j and k as two distinct indices different from imax, and if jmin ≠ imax, set j = jmin and k = another index ≠ imax, jmin. Let me write:

```python
        # pick j and k
        if jmin != imax:
            j = jmin
        else:
            j = -1
        k = -1
        # choose k first if j is fixed
        for t in range(m):
            if t != imax and t != j:
                k = t
                break
        if j == -1:
            j = k
            for t in range(m):
                if t != imax and t != k:
                    j = t
                    break
```

Hmm, this works: if jmin ≠ imax, j = jmin, then k = first index ≠ imax, j. If jmin == imax, then j = -1, and k = first index ≠ imax (since j=-1 never equals t), then j = first index ≠ imax and ≠ k. Good. Let me simplify: 

```python
        others = [t for t in range(m) if t != imax][:2]
        # others[0], others[1] exist since m >= 3
        if jmin != imax:
            j = jmin
            k = others[0] if others[0] != jmin else others[1]
        else:
            j = others[0]
            k = others[1]
```
Hmm, building the list comprehension over m elements is fine (2e5). But careful: `others[0] if others[0] != jmin else others[1]` ✓.

Actually simpler: 
```python
        cands = [t for t in range(m) if t != imax]
        j = jmin if jmin != imax else cands[0]
        k = cands[0] if cands[0] != j else cands[1]
```
✓.

Now, let's reconsider whether there's an issue if imax == jmin and m == 3: cands has 2 elements ✓.

Let me now also reconsider: should I double check the K=2 answers with a brute force in my head for some random small cases? Let me try a case where the optimal is 2 via (a=1,b=1) but where naive checks might miss. Intervals: N=5, M=3: [1,5]→ no that's K=1. Let's do: [2,4] and [1,5]... K=1. Hmm. Let's do N=5, M=3: [1,4], [2,3], [1,2]: 
- K=1: no.
- Case (2,0): A: L=1: [1,4] (R=4) and [1,2] (R=2) → maxR_A = 4, argA=0. B: R=5? none → skip.
- Case (1,1): sorted by (L asc, R desc): [1,4](0), [1,2](2), [2,3](1). p=0: maxR=-1 → maxR=4, argmax=0. p=1: 4 ≥ 2 ✓ → ops: idx0='1', idx2='2'. Check: type1 [1,4] covers 1-4; type2 [1,2] covers 3,4,5. Union = [1,5] ✓. Cost 2 ✓. Minimal? 1 impossible ✓.

Another: N=5, M=2: [1,3],[2,5] → K=2 via (2,0): A: L=1 → [1,3], maxR_A=3, argA=0; B: R=5 → [2,5], minL_B=2, argB=1; 2 ≤ 4 ✓ → ops "1 1" ✓ (matches sample 3).

Let me test sample 1 again through the code path: N=5, M=4: intervals (2,4),(3,5),(1,4),(2,5).
- K=1: L=1 and R=5? Interval 2 is (1,4) → no. No.
- Case (2,0): A: L=1 → interval 2 (R=4) → maxR_A=4, argA=2. B: R=5 → intervals 1 (3,5) and 3 (2,5) → minL_B = 2 (interval 3), argB=3. Check: 2 ≤ 4+1 ✓ → ops: idx2='1', idx3='1', others '0' → "0 0 1 1". Verify: [1,4] ∪ [2,5] = [1,5] ✓. Cost 2 ✓. Valid (different from sample but accepted since any optimal solution is fine).

Sample 2: N=5, M=4: intervals (1,3),(1,5),(2,4),(3,5). K=1: interval 1 is (1,5) ✓ → output "1\n0100" ✓ matches.

Sample 4: N=5, M=2: (1,3),(2,4).
- K=1: no.
- Case (2,0): A: L=1 → [1,3], maxR_A=3, argA=0. B: R=5 → none. skip.
- Case (1,1): sorted: [1,3](0), [2,4](1). p=0: maxR=-1→maxR=3. p=1: 3 ≥ 4? No → no containment.
- Case (0,2): sorted by L: [1,3](0),[2,4](1). p=0: minR=inf; then minR=3, argmin=0. p=1: 3 < 2? No → minR stays 3. No.
- m=2 < 3 → -1 ✓.

The code gives the right answers for all samples.

Now, let me reconsider one more time whether there might be feasible instances with M ≥ 3 where our answer of 3 is not optimal because... no, we check 1 and 2 completely first.

Hmm, but hold on. I want to triple-check the completeness of K=1 and K=2 checks, since the correctness hinges on it. Let me re-enumerate K=2 configurations exhaustively:

a=2, b=0: A = {i,j} type 1, i≠j; condition U(A) = [1,N].
a=1, b=1: A={i}, B={j}, i≠j; condition I_j ⊆ I_i.
a=0, b=2: B={i,j}, i≠j; condition I_i ∩ I_j = ∅.

Are there other configurations with |A|+|B| = 2? No. ✓

And K=1: a=1,b=0 (I_i = [1,N]) or a=0,b=1 (I_i = ∅, impossible) ✓.

Great.

Now, one more potential subtlety: in the case (a=2, b=0), what if the two intervals are the same interval? Not allowed (i≠j). Our check ensures argA ≠ argB ✓ (argA has L=1, argB has R=n; if same index then that interval is [1,n] which was excluded by K=1 check... wait, but what if the interval with L=1 and max R is different from the one with R=n and min L, obviously they're different indices unless there's only one interval which is [1,n] → excluded ✓).

Hmm, but careful: what if there's an interval with L=1 and R=n — that would have triggered K=1. So in the code path, no such interval exists, hence argA ≠ argB ✓.

Now let me think about whether the check `minL_B <= maxR_A + 1` could be satisfied with argA == argB... no as argued.

I think the solution is correct. Let me also think about potential integer issues: none.

One more consideration on performance: `sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))` creates tuples per element; for 2e5 it's fine.

Actually, we can do both checks with a single sort? check2a needs (L asc, R asc) and check2b needs (L asc, R desc). We can sort once by L asc and then derive. Eh, it's fine, two sorts of 2e5 elements ≈ 0.3s each at worst. Acceptable.

Actually, let me think about whether we can avoid the second sort: For check2a (disjoint pair), alternative approach: sort by R asc and check if min L so far... Let's think: we need ∃ pair with R_i < L_j. Sort by R ascending; then for each interval j, check if min{R_i : R_i ≤ R_j...}. Hmm, simplest: sort by L ascending and track min R. That's what I have. Alternatively sort by R ascending, track min L: for interval p in R-asc order, if minL_so_far > R_p → pair (argmin, p) with L_argmin > R_p ≥ R_argmin... wait need R_argmin < L_p: R_argmin ≤ R_p < L_argmin ✓ disjoint ✓. Both work. Fine, I'll just use the L-sorted version but I could reuse the (L asc, R desc) sort for check2b, then for check2a I need a different order. Hmm, in the (L asc, R desc) order, tracking min R: is that valid for detecting disjointness? For p in that order, if minR_so_far (over positions before p) < L_p → disjoint pair ✓. And completeness: if two intervals [a,b],[c,d] with b < c are disjoint: in (L asc, R desc) order, the one with L=a comes before the one with L=c ✓ (a < c). When processing the one with L=c, minR_so_far ≤ b < c ✓ detected. So yes! I can reuse the same sorted order for check2a. 

But careful: in the check2b loop, I return early when containment is found. If containment is found we output 2 anyway. So I can do both checks in a single loop: for each p in order: first check containment (maxR ≥ Rs[p]) → output; then check disjoint (minR < Ls[p]) → output; then update maxR and minR. Hmm, but order matters: if both trigger at different positions, whichever comes first in the loop. Both are valid answers for K=2. But careful about updating: at position p, if minR_so_far < Ls[p] we detect disjoint. But we must ensure we don't detect "disjoint" between an interval and itself — minR_so_far is over positions before p, so it's a different index ✓ (assuming no duplicate intervals causing argmin == p... no, argmin is from earlier positions ✓).

Hmm, but wait: could argmin and p be the same interval? No ✓.

Let me combine into one loop for efficiency:

```python
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    minR = INF; argmin = -1
    for p in order:
        rp = Rs[p]; lp = Ls[p]
        if maxR >= rp:
            # containment: type1 = argmax, type2 = p
            ...
            return
        if minR < lp:
            # disjoint: both type 2
            ...
            return
        if rp > maxR: maxR = rp; argmax = p
        if rp < minR: minR = rp; argmin = p
```

This is fine. Both checks are complete with this order as argued (for check2b, the argument used (L asc, R desc) order ✓; for check2a, the argument: if disjoint pair exists with intervals [a,b] (a smaller L) and [c,d], then when processing the one with L=c (or if L equal? no, disjoint requires L differ... if [a,b] and [c,d] disjoint then b < c or d < a; in the first case a < c so a comes first in sorted order; when processing the c-interval, minR ≤ b < c ✓).

Hmm, one subtlety: when two intervals have the same L, they can't be disjoint ✓ so no issue.

OK let me write the final code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:3+2*m:2]))

    out = sys.stdout

    # K = 1
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops = ['0'] * m
            ops[i] = '1'
            out.write("1\n" + "".join(ops) + "\n")
            return

    # K = 2 : two type-1 ops covering [1,n]
    maxR_A = -1; argA = -1
    minL_B = n + 1; argB = -1
    for i in range(m):
        l = Ls[i]; r = Rs[i]
        if l == 1 and r > maxR_A:
            maxR_A = r; argA = i
        if r == n and l < minL_B:
            minL_B = l; argB = i
    if argA >= 0 and argB >= 0 and minL_B <= maxR_A + 1:
        ops = ['0'] * m
        ops[argA] = '1'
        ops[argB] = '1'
        out.write("2\n" + "".join(ops) + "\n")
        return

    # K = 2 : containment / disjoint
    INF = float('inf')
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    minR = INF; argmin = -1
    for p in order:
        rp = Rs[p]; lp = Ls[p]
        if maxR >= rp:
            ops = ['0'] * m
            ops[argmax] = '1'
            ops[p] = '2'
            out.write("2\n" + "".join(ops) + "\n")
            return
        if minR < lp:
            ops = ['0'] * m
            ops[argmin] = '2'
            ops[p] = '2'
            out.write("2\n" + "".join(ops) + "\n")
            return
        if rp > maxR:
            maxR = rp; argmax = p
        if rp < minR:
            minR = rp; argmin = p

    # K = 3
    if m >= 3:
        imax = 0
        for i in range(1, m):
            if Ls[i] > Ls[imax]:
                imax = i
        jmin = 0
        for i in range(1, m):
            if Rs[i] < Rs[jmin]:
                jmin = i
        c1 = -1; c2 = -1
        for t in range(m):
            if t == imax:
                continue
            if c1 == -1:
                c1 = t
            elif c2 == -1:
                c2 = t
                break
        if jmin != imax:
            j = jmin
            k = c1 if c1 != jmin else c2
        else:
            j = c1
            k = c2
        ops = ['0'] * m
        ops[imax] = '2'
        ops[j] = '2'
        ops[k] = '1'
        out.write("3\n" + "".join(ops) + "\n")
        return

    out.write("-1\n")

main()
```

Wait, there's an issue with minL_B initialization: `minL_B = n + 1` and then the condition `l < minL_B` — fine since L ≤ N.

Hmm, one thing: in the containment check, when maxR = -1 initially and rp ≥ 1, `maxR >= rp` is false ✓.

Let me trace a potential issue: the containment check triggers when maxR ≥ rp. Suppose the first element has R = 5 and the second has R = 5 as well but different L: e.g., [1,5] and [2,5]: then maxR = 5 ≥ 5 ✓ → containment: I_[2,5] ⊆ I_[1,5] ✓ → type1 on [1,5] covers [1,5] = everything → but then that's a K=1 case which we already handled ([1,5] with L=1, R=n=5). Hmm, if n=5 and the interval is [1,5] we'd have returned K=1. But consider [2,5] and [3,5] with n=7: containment found: type1 on [2,5], type2 on [3,5]: coverage: [2,5] ∪ comp([3,5]) = [2,5] ∪ ([1,2]∪[6,7]) = [1,2]∪[2,5]∪[6,7] = [1,7] ✓. 

Now let me reconsider: is `minR < lp` check correct in the combined loop? We update minR after the checks, so minR is the min over strictly previous positions ✓.

Let me also double check the combined loop's correctness for check2a completeness once more: We need to detect if any two intervals are disjoint. Suppose intervals X = [a,b] and Y = [c,d] with b < c (so a ≤ c-1 < ... a could be > c? If b < c and a ≤ b then a < c). In sorted order by (L asc, R desc), X comes before Y since a < c ✓. When processing Y, minR ≤ b < c = L_Y ✓ → detected (unless we returned earlier, which is fine).

Great.

Hmm, now let me reconsider one more time the case analysis for the "K=3" output. We need m ≥ 3. What if m ≥ 3 but the checks for K=1, K=2 failed — output 3 ✓ correct since 3 is achievable.

Hmm, but actually, wait. I want to re-examine: is it possible that K=2 is achievable in a way I haven't considered because a or b could be... no, a+b=2 with nonneg integers gives exactly the three cases ✓.

Let me also think about a weird edge: what if M ≥ 3 but the answer is 2 via a case I mis-implemented... Let me write a brute force in my head for a few random small cases and compare. Let's do a systematic small test: N=3, all possible M=3 interval sets from {[1,1],[1,2],[1,3],[2,2],[2,3],[3,3]}. Hmm, that's 6^3 = 216 cases. Let me instead reason about the theory once more, which I'm fairly confident about.

Actually, let me do a sanity brute-force check differently: think about the problem as a set-cover-ish problem and verify with a small script mentally... I'll trust the derivation.

Hmm, but let me reconsider one thing: the claim "K ≤ 3 whenever M ≥ 3". Let me test with a potential counterexample: N=2, M=3, intervals [1,1],[1,1],[2,2]. K=1? no. K=2: case (2,0): A: L=1 → max R among L=1 intervals = 1, argA=0. B: R=2 → interval 2 ([2,2]), minL_B=2, argB=2. Check: 2 ≤ 1+1 = 2 ✓ → ops: idx0='1' ([1,1]), idx2='1' ([2,2]) → union [1,2] ✓ cost 2 ✓.

Another: N=2, M=3, intervals [1,1],[1,1],[1,1]. K=2: case (2,0): A: maxR_A=1, argA=0; B: R=2? none. Case (1,1): sorted: all (1,1); p=0: maxR=-1 → maxR=1,argmax=0; p=1: maxR=1 ≥ 1 ✓ → ops: idx0='1', idx1='2': coverage: [1,1] ∪ [2,2] = [1,2] ✓ cost 2 ✓.

Another: N=1000000, M=200000 with intervals designed so that the answer is 3. E.g., intervals all containing a common point with no containment... hmm, with no containment and pairwise intersecting. Example: intervals [i, 200001-i] for i=1..200000? Then [1,200000] and [2,199999]: containment ([2,199999] ⊆ [1,200000]) → K=2 detected. Hmm. To avoid containment: intervals must be "staircase" in both directions: sorted by L, R must be decreasing... but also they must pairwise intersect. E.g., intervals [i, 200001 - i]... no. Let's think: containment-free means: for any two intervals, neither contains the other. And pairwise intersecting. Example: intervals [i, i+k]... no, those get disjoint. Hmm: pairwise intersecting means common point c. Containment-free: for i≠j, not (L_i ≤ L_j and R_i ≥ R_j). So the (L, R) points form an antichain in the dominance order: sorted by L ascending, R must be strictly decreasing. But they all contain c: L_i ≤ c ≤ R_i. Sorted by L asc → R strictly decreasing, all containing c. Then two covering [1,N]: need L=1 (or min L) and R=N. With the antichain: e.g., N=10^6, M=2*10^5: intervals [1, 5*10^5], [2, 4*10^5], ..., decreasing both. Hmm, but for K=2 we need two intervals covering [1,N]: min L = 1 and max R = N: the interval with L=1 is the first, with the largest R = the first too (since R decreasing). So we'd need the first interval to have L=1 and R=N → [1,N] → K=1. So if min L > 1 → case (2,0) fails ✓. And containment fails ✓. And disjoint fails (common point) ✓. So answer 3 ✓. E.g., N=1000000, intervals [2, 999999], [3, 999998], ..., all containing point 500000. Then answer 3. Our construction: imax = index with max L = last one, jmin = index with min R = last one → imax == jmin. c1, c2 = first two indices ≠ imax. ops: imax='2', c1='2', c2='1'. Let's verify: I_imax = [M+1, N-M] (the smallest interval), I_c1 and I_c2 are bigger intervals containing I_imax. T_B = I_imax ∩ I_c1 = I_imax ⊆ I_c2 = U(A) ✓. Coverage: position p: if p ∈ I_c2 covered by type1; else p ∉ I_c2 means p outside the smallest interval's... hmm, need p ∉ I_imax or p ∉ I_c1, i.e., p ∉ I_imax (since I_imax ⊆ I_c1). So if p ∉ I_c2 ⊇ I_imax then p ∉ I_imax → covered by type-2 ops (both don't contain p) ✓. Yes correct.

Alright. I'm fairly confident.

Let me now also handle potential input format issues: what if the input has fewer tokens than expected? Not our concern.

One more: the output format requires "K" on the first line and then the ops string on the second line. For -1, print "-1". ✓

Let me finalize.

Actually hold on. I want to reconsider the K=2 case (a=1,b=1) detection in the combined loop once more. The loop returns at the FIRST position p where either condition triggers. Suppose at position p, containment triggers with (argmax, p). We output ops[argmax]='1', ops[p]='2'. Valid ✓.

But there's a subtle issue: what if argmax == p? Impossible ✓.

Another subtle thing: in the disjoint check, ops[argmin]='2' and ops[p]='2' with argmin ≠ p ✓.

Alright. Also potential issue: what if m is 0? Constraint says M ≥ 1. Fine.

Let me also consider: reading with `data[2:2+2*m:2]` — if data has exactly 2+2m elements, this is fine.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:3+2*m:2]))
    w = sys.stdout.write

    # K = 1: a single op 1 with [L,R] = [1,N]
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops = ['0'] * m
            ops[i] = '1'
            w("1\n" + "".join(ops) + "\n")
            return

    # K = 2, two type-1 ops covering [1,N]
    maxR_A = -1; argA = -1
    minL_B = n + 1; argB = -1
    for i in range(m):
        l = Ls[i]; r = Rs[i]
        if l == 1 and r > maxR_A:
            maxR_A = r; argA = i
        if r == n and l < minL_B:
            minL_B = l; argB = i
    if argA >= 0 and argB >= 0 and minL_B <= maxR_A + 1:
        ops = ['0'] * m
        ops[argA] = '1'
        ops[argB] = '1'
        w("2\n" + "".join(ops) + "\n")
        return

    # K = 2, containment or disjoint pair
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    minR = n + 1; argmin = -1
    for p in order:
        rp = Rs[p]; lp = Ls[p]
        if maxR >= rp:
            ops = ['0'] * m
            ops[argmax] = '1'
            ops[p] = '2'
            w("2\n" + "".join(ops) + "\n")
            return
        if minR < lp:
            ops = ['0'] * m
            ops[argmin] = '2'
            ops[p] = '2'
            w("2\n" + "".join(ops) + "\n")
            return
        if rp > maxR:
            maxR = rp; argmax = p
        if rp < minR:
            minR = rp; argmin = p

    if m >= 3:
        imax = 0
        for i in range(1, m):
            if Ls[i] > Ls[imax]:
                imax = i
        jmin = 0
        for i in range(1, m):
            if Rs[i] < Rs[jmin]:
                jmin = i
        c1 = -1; c2 = -1
        for t in range(m):
            if t == imax:
                continue
            if c1 < 0:
                c1 = t
            else:
                c2 = t
                break
        if jmin != imax:
            j = jmin
            k = c1 if c1 != jmin else c2
        else:
            j = c1
            k = c2
        ops = ['0'] * m
        ops[imax] = '2'
        ops[j] = '2'
        ops[k] = '1'
        w("3\n" + "".join(ops) + "\n")
        return

    w("-1\n")

main()
```

Hmm, one issue: `minR = n + 1` initial — for the disjoint check we want minR = infinity initially; using n+1 is fine since all R ≤ n, so the first element updates minR to ≤ n... wait, if the first element's R is, say, n, then minR stays n+1? `if rp < minR` with rp = n and minR = n+1 → yes updates ✓. Good, since all R ≤ n < n+1, the first iteration always updates ✓.

Similarly for maxR = -1 initial ✓.

Wait, there's a subtle issue with the combined loop: the containment check `maxR >= rp` might trigger on the very first element? maxR = -1, rp ≥ 1 → no ✓.

Now, let me reconsider: is there a scenario where the containment check gives a false positive? `maxR >= rp` where maxR = R of argmax, and argmax comes before p in the sorted order → L_argmax ≤ L_p ✓, R_argmax ≥ R_p ✓ → I_p ⊆ I_argmax ✓. Valid.

And the disjoint check: minR < lp where minR = R of argmin, argmin before p → L_argmin ≤ L_p, R_argmin < L_p ≤ L_p ✓ → R_argmin < L_p means intervals [L_argmin, R_argmin] and [L_p, R_p] are disjoint ✓ (since R_argmin < L_p).

Great.

Hmm, one more consideration about the problem: does the problem allow the same operation to be "used" in multiple ways? No, each op gets exactly one of {0,1,2} ✓. Our solution assigns exactly one per op ✓.

Let me finally double check the output when K=3 but some ops... the ops array has '0' for all except three ✓.

I also want to reconsider: could the answer be 0? Only if N=0, not possible ✓.

Let me think about whether there might be an issue with the problem's expected output when K = -1: print -1 ✓.

I think we're done. Let me write the final answer.

Actually, hold on. Let me reconsider the case M ≥ 3 but where our K=2 checks might miss a valid K=2 solution due to the specific structure. Let me brute-force a tricky configuration mentally:

N=4, M=3: intervals [1,2],[3,4],[2,3]. 
- K=1: no.
- Case (2,0): A: L=1 → [1,2], maxR_A=2, argA=0. B: R=4 → [3,4], minL_B=3, argB=1. Check 3 ≤ 3 ✓ → ops: 0→'1', 1→'1': [1,2]∪[3,4] = [1,4] ✓. Cost 2 ✓.

N=4, M=3: [1,2],[2,3],[3,4]:
- (2,0): maxR_A=2 (argA=0); minL_B=3 (argB=2); 3 ≤ 3 ✓ → [1,2]∪[3,4] ✓ cost 2.

N=4, M=3: [1,3],[2,4],[2,4]:
- K=1 no. (2,0): maxR_A = 3, argA=0; B: R=4 → [2,4] (idx1), minL_B=2, argB=1; check 2 ≤ 4 ✓ → ops 0→'1',1→'1' → [1,3]∪[2,4]=[1,4] ✓ cost 2.

N=6, M=3: [1,2],[2,3],[4,5]:
- K=1 no. (2,0): maxR_A=2 (argA=0); B: R=6? none. → skip.
- containment: sorted by (L asc, R desc): [1,2](0), [2,3](1), [4,5](2). p=0: maxR=-1<2 → maxR=2,argmax=0. p=1: 2≥3? no; minR: initially n+1=7 < L=2? no; then minR=2. p=2: maxR=2 ≥ 5? no; minR=2 < 4 ✓ → disjoint → ops: argmin (which is idx0 with R=2) → '2', p=idx2 → '2'. Check: comp([1,2]) = [3,6], comp([4,5]) = [1,3]∪[6,6] → union = [1,3]∪[6,6]∪[3,6] = [1,6] ✓ cost 2 ✓.

Good.

Another: N=6, M=3: [2,4],[3,5],[4,6]:
- K=1 no. (2,0): A: L=1? none → skip. 
- containment: sorted: [2,4](0),[3,5](1),[4,6](2): p=0: maxR=-1 → maxR=4, argmax=0; minR: 7<2? no → minR=4,argmin=0. p=1: maxR=4 ≥ 5? no; minR=4 < 3? no; rp=5 > 4 → maxR=5, argmax=1; rp=5 < 4? no. p=2: maxR=5 ≥ 6? no; minR=4 < 4? no; update. → no K=2.
- K=3: imax = argmax L = idx2 (L=4); jmin = argmin R = idx0 (R=4). jmin ≠ imax → j = 0; c1 = first index ≠ 2 → 0; but c1 == jmin → k = c2 = first index ≠ 2 with c1=0 taken → k=1. So ops: imax=2 → '2', j=0 → '2', k=1 → '1'. Check: type2 on [2,4] covers {1,5,6}; type2 on [3,5] covers {1,2,6}; type1 on [4,6] covers {4,5,6}. Union: {1,5,6} ∪ {1,2,6} ∪ {4,5,6} = {1,2,4,5,6} — missing 3! 

Wait, that's a bug?! Let me recheck. The theory: I_imax ∩ I_j = [maxL, minR] = [4, 4] = {4} ⊆ I_k = [3,5] ✓. So T_B = {4} and U(A) = [3,5] ⊇ {4} ✓. Then coverage: every position p: if p ∈ U(A) = [3,5] ✓ covered by type-1 op k. Else p ∉ [3,5], i.e., p ∈ {1,2,6}: need p ∉ T_B = {4} ✓ → covered by type-2 ops (either one, since both don't contain p... wait, we need at least one type-2 op not containing p). p=1: I_j = [2,4] contains 1! I_imax = [4,6] doesn't contain 1 ✓ → op imax covers 1 ✓. p=2: I_j = [2,4] contains 2; I_imax = [4,6] doesn't contain 2 ✓ → covered ✓. p=6: I_j = [2,4] doesn't contain 6 ✓ → covered ✓. 

So coverage should be: op imax (type 2 on [4,6]) covers {1,2,3,5} — I made an arithmetic error above! comp([4,6]) with N=6 = {1,2,3} ∪ {7,...} = {1,2,3}. Let me redo: type 2 on [4,6] covers positions not in [4,6] = {1,2,3}. type 2 on [2,4] covers {1,5,6}. type 1 on [3,5] covers {3,4,5}. Union: {1,2,3} ∪ {1,5,6} ∪ {3,4,5} = {1,2,3,4,5,6} ✓ All covered ✓. I earlier miscomputed comp([2,4]) as {1,5,6} ✓ that's right, and comp([4,6]) = {1,2,3} (I wrote {1,5,6} wrongly). Good.

So the answer is 2 here? Let's double check whether K=2 is possible for [2,4],[3,5],[4,6] with N=6: 
- (2,0): need min L = 1 → no interval has L=1 → position 1 uncovered by any type-1 op. So no.
- (1,1): containment: [2,4] ⊆ [3,5]? no. [3,5] ⊆ [4,6]? no. etc. No.
- (0,2): disjoint: all contain 4 → no.
So K=3 ✓ correct.

Good, the code handles it.

Now let me double check the earlier manual error doesn't affect anything else.

One more test: N=6, M=3: [2,4],[3,5],[1,6]→ K=1.

Let me also verify a case where jmin == imax and m=3: N=6, intervals [3,4],[2,5],[1,6]: K=1 ([1,6]) → returned. Let's pick N=6, intervals [3,4],[2,5],[2,5]: 
- K=1 no. (2,0): A: L=1? none. skip. containment: sorted by (L asc, R desc): [2,5](1), [2,5](2), [3,4](0). p=0: maxR=-1 → maxR=5, argmax=1; minR=5, argmin=1. p=1: maxR=5 ≥ 5 ✓ → containment → ops[1]='1', ops[2]='2'. Check: type1 [2,5] covers 2-5; type2 [2,5] covers {1,6} → union [1,6] ✓ cost 2 ✓.

OK. Now the case jmin == imax: need the max-L interval to also be the min-R interval. E.g., N=6, intervals [4,4],[2,5],[3,6]: L: 4,2,3 → imax = 0 (L=4). R: 4,5,6 → jmin = 0 (R=4). So imax == jmin = 0. c1 = 1, c2 = 2. j = 1, k = 2. ops: 0→'2' ([4,4] → covers {1,2,3,5,6}), 1→'2' ([2,5] → covers {1,6}), 2→'1' ([3,6] → covers 3,4,5,6). Union: {1,2,3,5,6} ∪ {3,4,5,6} = all ✓. Cost 3. Is 2 possible? (2,0): min L = 2 ≠ 1 → no. (1,1): containment? [4,4] ⊆ [2,5]? L 2 ≤ 4 ✓, R 5 ≥ 4 ✓ → YES! [4,4] ⊆ [2,5]. So K=2 detected in the containment check. Let's trace: sorted by (L asc, R desc): [2,5](1), [3,6](2), [4,4](0). p=0: maxR=-1 → maxR=5,argmax=1; minR=5,argmin=1. p=1: maxR=5 ≥ 6? no; minR=5 < 3? no; rp=6>5 → maxR=6,argmax=2. p=2: maxR=6 ≥ 4 ✓ → containment → ops[2]='1' ([3,6]), ops[0]='2' ([4,4]). Check: type1 [3,6] covers 3-6; type2 [4,4] covers {1,2,5} → union = {1,2,3,4,5,6} ✓ cost 2 ✓.

Good.

I'm now confident. Let me finalize.

One last thought on reading input performance: `data[2:2+2*m:2]` creates a list of byte strings via slicing (fast), then map(int, ...) ✓.

Final answer below.
</thinking>

## Analysis

Each operation is either:
- **type 1** on op *i*: covers interval $I_i=[L_i,R_i]$
- **type 2** on op *i*: covers complement of $I_i$

Let $A$ = set of ops made type 1, $B$ = ops made type 2 (disjoint sets). All positions covered iff:
- $B=\emptyset$: $\bigcup A = [1,N]$, or
- $B\ne\emptyset$: $T_B=\bigcap_{i\in B}I_i \subseteq \bigcup_{i\in A} I_i$.

**Key observation: the answer is at most 3.**
If $M\ge 3$, pick $i=\arg\max L$, $j=\arg\min R$. Then $I_i\cap I_j=[\max L,\min R]$ is contained in *every* interval, so taking any third op $k$ as type 1 covers that intersection → cost 3 always works. If $M\le 2$ then cost ≤ 2 or impossible. So we only must test $K=1,2$ completely:

- **K=1**: some op with $[L_i,R_i]=[1,N]$.
- **K=2**, three exhaustive cases:
  - $(a{=}2,b{=}0)$: two type‑1 ops covering $[1,N]$: need one with $L=1$, one with $R=N$, adjacent/overlapping ⟺ $\min L_{[R=N]} \le \max R_{[L=1]}+1$ (these two sets are disjoint since no $[1,N]$ interval exists).
  - $(a{=}1,b{=}1)$: need $i\ne j$ with $I_j\subseteq I_i$ (sort by $L$ asc, $R$ desc; compare with prefix max of $R$).
  - $(a{=}0,b{=}2)$: two disjoint intervals (same sorted order; compare with running min of $R$).

Otherwise, if $M\ge3$ print the constructive 3‑op solution, else `-1`.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:3+2*m:2]))
    w = sys.stdout.write

    # K = 1
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops = ['0'] * m; ops[i] = '1'
            w("1\n" + "".join(ops) + "\n"); return

    # K = 2 : two type-1 ops covering [1,N]
    maxR_A = -1; argA = -1
    minL_B = n + 1; argB = -1
    for i in range(m):
        l = Ls[i]; r = Rs[i]
        if l == 1 and r > maxR_A:
            maxR_A = r; argA = i
        if r == n and l < minL_B:
            minL_B = l; argB = i
    if argA >= 0 and argB >= 0 and minL_B <= maxR_A + 1:
        ops = ['0'] * m; ops[argA] = '1'; ops[argB] = '1'
        w("2\n" + "".join(ops) + "\n"); return

    # K = 2 : containment  or  disjoint pair
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    maxR = -1; argmax = -1
    minR = n + 1; argmin = -1
    for p in order:
        rp = Rs[p]; lp = Ls[p]
        if maxR >= rp:                      # I_p subset of I_argmax
            ops = ['0'] * m; ops[argmax] = '1'; ops[p] = '2'
            w("2\n" + "".join(ops) + "\n"); return
        if minR < lp:                       # disjoint
            ops = ['0'] * m; ops[argmin] = '2'; ops[p] = '2'
            w("2\n" + "".join(ops) + "\n"); return
        if rp > maxR:
            maxR = rp; argmax = p
        if rp < minR:
            minR = rp; argmin = p

    # K = 3
    if m >= 3:
        imax = 0
        for i in range(1, m):
            if Ls[i] > Ls[imax]: imax = i
        jmin = 0
        for i in range(1, m):
            if Rs[i] < Rs[jmin]: jmin = i
        c1 = -1; c2 = -1
        for t in range(m):
            if t == imax: continue
            if c1 < 0: c1 = t
            else:
                c2 = t; break
        if jmin != imax:
            j = jmin
            k = c1 if c1 != jmin else c2
        else:
            j = c1; k = c2
        ops = ['0'] * m; ops[imax] = '2'; ops[j] = '2'; ops[k] = '1'
        w("3\n" + "".join(ops) + "\n"); return

    w("-1\n")

main()
```

Verification on the samples: sample 1 → `2 / 0 0 1 1` (optimal), sample 2 → `1 / 0100`, sample 3 → `2 / 11`, sample 4 → `-1`.