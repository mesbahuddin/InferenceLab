<thinking>
Let me think about this problem.

This is AtCoder problem... Let me recall. "There is an integer sequence x... Operation 0/1/2 ... minimize cost". This looks like ABC 219 F? Hmm. Actually let me think it's ARC problem "Set Interval Sum"? No.

Let me think from scratch.

We need to cover [1,N] with chosen intervals. Each chosen operation type 1 with (L,R) covers [L,R], type 2 covers complement of [L,R] which is [1,L-1] ∪ [R+1,N]. Unchosen covers nothing.

We want to minimize the number of chosen operations such that the union covers [1,N].

Observations: If we choose at most one operation, we need either some interval equals [1,N] (type 1, cost 1), or... type 2 covers [1,L-1] ∪ [R+1,N]; for that to cover [1,N] we need... [1,L-1]∪[R+1,N] ⊇ [1,N] requires N ≤ R+1 and 1 ≤ ... Actually if L=1 and R=N then complement is empty. So type 2 with (L,R) covers everything only if complement contains [1,N], i.e., 1 ∈ [1,L-1] means L>1... hmm, if L=1, then [1,0] empty and [R+1,N]. For that to be [1,N] we need R=0, impossible. If L>1, then 1∈[1,L-1], and N needs to be in [R+1,N] i.e. R<N, and also need all of [1,N] covered: [1,L-1]∪[R+1,N] = [1,N] requires... For j in [L-1, R], not covered unless L-1 ≥ N or R+1 ≤ 1. Since L ≥ 2 so L-1≥1, so need L-1 ≥ N meaning L > N impossible, or R ≤ 0. Hmm wait, we need [1,L-1] ∪ [R+1,N] ⊇ [1,N]. Points in [L, R] must be covered by either [1,L-1] (no) or [R+1,N] (no, since R ≤ j ≤ R means j ≥ R+1 false). So no. So type 2 alone never covers all. So minimum cost 1 iff there's an interval [1,N].

Cost 0 iff N... never, since x all zero. So minimum is at least 1.

Now general: we want minimal number of operations. This is a covering problem. Known result: answer is at most 2? Hmm, let's think. Suppose there exist intervals. Let's think about which pairs cover.

Actually, I recall this problem: AtCoder ABC 244 E? No... Let's think: it's "ARC 132 ?" Hmm.

Let me think about the structure. Let's denote intervals [L_i, R_i]. Type 1 covers [L,R]. Type 2 covers [1,L-1] ∪ [R+1,N].

Goal: cover [1,N].

Case: cost 1 possible iff min over type-1 candidates of full coverage: exists i with L_i=1, R_i=N.

Cost 2: pairs (i,j) with operations. Possibilities:
- two type 1: [L_i,R_i] ∪ [L_j,R_j] = [1,N].
- one type 1 [L,R] and one type 2 [L',R'] covering [1,L-1]∪[R+1,N] ⊇ [1,N]\[L,R]: need L'=1 (so that left part [1,L-1] covered by [1,L'-1] empty... wait). Let's compute: Type-2 covers everything except [L',R']. So combined coverage = complement([L',R']) ∪ [L,R] ⊇ [1,N] iff [L,R] ⊇ [L',R'] ... i.e. [L',R'] ⊆ [L,R]. So if there's an interval contained in another interval... wait, careful: with type 1 chosen on interval [L,R] and type 2 chosen on interval [L',R'], need [1,N] \ [L',R'] ⊆ [L,R]. That's [L',R'] ⊇ [1,N]\[L,R] = [1,L-1]∪[R+1,N]. So L' ≤ 1 and L' ≥ 2 contradiction unless L=1... Let's be careful: If L=1, then [1,N]\[L,R] = [R+1,N]. Need [L',R'] ⊇ [R+1,N], i.e. L' ≤ R+1 and R' ≥ N. So if there's an interval with R' = N and L' ≤ R+1 for some interval with L=1... Actually we could also have type 2 pair: two type-2 ops cover [1,N] iff complements' union = [1,N], i.e. intersections [L_i,R_i] ∩ [L_j,R_j] = ∅ and... complement(A) ∪ complement(B) = complement(A∩B) = [1,N] iff A∩B = ∅. So two type-2 ops with disjoint intervals cover everything! That's easy.

So cost 2 conditions:
(a) Two type-1 intervals whose union is [1,N]: i.e., sorted by L, some i with L_i = 1 and there's j with R_j = N and the union covers everything. E.g., interval [1,a] and [b,N] with b ≤ a+1. Actually more general: L_i=1, R_j=N, and need [1,R_i] ∪ [L_j,R_j] ⊇ [1,N]: requires R_i ≥ L_j - 1. Since we can pick the best.

Actually generally, union of two intervals covers [1,N] iff one has L=1 and other has R=N and they intersect or are adjacent (L_j ≤ R_i + 1) — or they're the same interval = [1,N] (cost 1 case).

(b) Type 1 [L,R] with L=1... wait, let's redo: type1 [L,R], type2 [L',R'] where [L',R'] ⊇ [1,N]\[L,R]. If L ≥ 2 and R ≤ N-1, then complement is [1,L-1]∪[R+1,N] which contains points 1 and N; a single interval [L',R'] containing both 1 and N means [L',R'] = [1,N], then [L',R'] ⊇ complement trivially and type 2 covers everything. Actually if [L',R'] = [1,N], type 2 covers nothing. Oops! Type 2 with [L',R'] = [1,N] means set x_j = 1 for j not in [1,N] → does nothing. Right, complement. So we need [L',R'] to not contain the complement. Hmm I messed up.

Let me redo: Type 2 on (L',R'): sets x_j = 1 for j ∉ [L',R']. Combined with type 1 on (L,R): union of coverage = [L,R] ∪ ([1,N] \ [L',R']). Need this = [1,N], i.e. [1,N] \ [L,R] ⊆ [1,N] \ [L',R'], i.e. [L',R'] ⊆ [L,R]. So the type-2 interval must be a subset of the type-1 interval. So condition: exists pair (i,j) with [L_j, R_j] ⊆ [L_i, R_i], i ≠ j, and then cost 2 (op i = 1, op j = 2). Wait but then combined coverage is everything, but is order an issue? Operations are order-independent since setting to 1 only. Yes.

Hmm but careful: type 1 on [L,R] covers [L,R]; type 2 on [L',R'] ⊆ [L,R] covers complement, which includes [1,L-1] and [R+1,N] plus parts of [L,R]. So total coverage = [1,N]. Yes.

(c) Two type-2: need the two intervals disjoint (as sets): [L_i,R_i] ∩ [L_j,R_j] = ∅, i.e. R_i < L_j or R_j < L_i.

So minimum cost is 1 iff exists interval = [1,N]. Cost 2 iff any of:
- two disjoint intervals (type2 + type2),
- one interval containing another (type1 + type2) — with the container being type 1 and contained being type 2,
- two type-1 intervals covering [1,N] (one starting at 1, one ending at N, adjacent or overlapping).

Otherwise cost 3? Let's check: is 3 always achievable if not -1? Hmm, when is it -1? Example 4: intervals [1,3] and [2,4] in N=5. Both overlap, neither contains the other, union is [1,4] ≠ [1,5]. So -1.

Hmm, so it's not simply "cover exists". Let's think more.

Let's think about cost 3 and higher. Actually, I recall this problem: AtCoder ABC "Set" ... Let me think about the known solution.

Hmm, let me think: I believe this is ABC 219 or ARC 130 something. Let me just think it through.

Key insight: Let's consider the answer being small (≤ 3 or so). Let's think about the general structure.

Let's think about which sets can be covered. Let's define for each interval, we can use type 1 (cover [L,R]) or type 2 (cover complement). We need to select a subset S with operations assigned to cover [1,N].

Claim: The answer is at most 2 if achievable... no, sample 3: intervals [1,3] and [2,5], N=5. Neither contains the other, they overlap, they're not disjoint. But union = [1,5] which covers everything: so type 1 on both, cost 2. Yes matches sample output "1 1".

Sample 1: intervals [2,4],[3,5],[1,4],[2,5]. N=5. [2,4] and ... [1,4] contains [2,4], so type1 on [1,4] + type2 on [2,4] → cost 2. Output says cost 2 with ops "2 0 1 0": op1 = type 2 on [2,4], op3 = type 1 on [1,4]. Yes.

Sample 2: [1,3],[1,5],[2,4],[3,5]. [1,5] exists → cost 1 via type 1 on interval 2 (L=1,R=5). Output "0 1 0 0". Yes.

Sample 4: [1,3],[2,4]: cost 2 impossible. Can we do cost 3? With two ops... cost 3 with three ops: we have only 2 intervals. So with M=2 we can't do 3. So -1. Right, number of ops ≤ M anyway.

So: -1 condition: when can't cover? Hmm.

Let's think: The answer is -1 when it's impossible. Let's characterize: with all intervals used as type 1 (maximum coverage for each interval as [L,R]) — but type 2 intervals cover complement which might help cover the extremes. Hmm, using type 2 on a narrow interval covers almost everything, which is very good. So actually if M ≥ 2 and there are two intervals that are... hmm.

Let's think again: using a type 2 op on interval [L',R'] covers [1,L'-1] ∪ [R'+1,N]. So a single type-2 op covers everything except the middle part [L',R']. So with one type-2 op plus one type-1 op we can cover everything if some type-1 interval ⊇ [L',R'].

Alternatively two type-2 ops cover everything if they're disjoint, or if their union of complements is [1,N], which means their intersection is empty. Hmm, so [1,3] and [2,4] intersect → not disjoint.

So with intervals [1,3] and [2,4], possible coverages: type1 on [1,3], type1 on [2,4], type2 on [1,3] covers {4,5}, type2 on [2,4] covers {1,5}. Any combination: 
- {4,5} ∪ {1,5} = {1,4,5} missing 2,3. 
- type1 [1,3] ∪ type1 [2,4] = [1,4], missing 5.
- type1[1,3] ∪ type2[1,3] = [1,5] — wait! type 2 on [1,3] covers {4,5}; type 1 on [1,3] covers [1,3]. Union = [1,5]! Cost 2. Hmm! But wait, that's the case "[L',R'] ⊆ [L,R]" with equality. Indeed [1,3] ⊆ [1,3]. So it's allowed! Then sample 4 would have cost 2 = "1 1" (type 1 on both). But sample says -1. Hmm, so type 1 on [1,3] and type 1 on [2,4] gives [1,4], missing 5. Type 1 on [1,3] + type 2 on [2,4]: type2 on [2,4] covers {1,5}. Union = [1,5]! That covers everything. Cost 2. But sample output says -1?!

Wait, sample 4 input is:
```
5 2
1 3
2 4
```
Output -1. Hmm, so my reasoning must be wrong. Let me re-read the problem statement.

"Operation 2: For each integer j with 1 ≤ j ≤ N, if L_i ≤ j ≤ R_i does not hold, set x_j = 1."

Hmm so op 2 on (2,4) sets x_1 = 1 and x_5 = 1. Op 1 on (1,3) sets x_1..x_3 = 1. Total: x = (1,1,1,0,1) — missing x_4! Oh I see, I made an error: type1 [1,3] covers [1,3], type2 [2,4] covers {1,5}. Union = {1,2,3,5}, missing 4. Right, I need [L',R'] ⊆ [L,R] with type 1 on [L,R]. Here [2,4] ⊄ [1,3]. So condition fails. Good.

OK so my conditions are right. Let me recheck: cost 2 conditions:
(a) two type-1 with union [1,N];
(b) type-1 on [L,R], type-2 on [L',R'] with [L',R'] ⊆ [L,R];
(c) two type-2 with disjoint intervals.

Hmm, note (b) includes the case where [L',R'] equals [L,R] but that requires two different intervals i≠j (or same interval used twice — not allowed, each operation used once with one op type). So we need i ≠ j.

Hmm wait, but also (b) with i = j? No, each operation is one op.

Now what about cost 3 and more? Let's think about whether the answer is always ≤ 3 when achievable, or if we need a general algorithm.

I think this problem is AtCoder ABC 250 F? Hmm. Let me think about it as: I recall a problem where the answer relates to: sort intervals, and the answer is min over ... Let me think about the general problem more carefully.

Think of it as: we need to cover [1,N]. Consider a set S of operations with assigned types. Suppose k type-1 ops covering intervals A_1..A_k and (m-k) type-2 ops with complements.

Total coverage = (∪ A_i) ∪ (∩ of complements of type-2 intervals) = ∪A_i ∪ [1,N] \ (∩ B_j) where B_j are the type-2 intervals.

So we need [1,N] \ ∪A_i ⊆ ∪ complements, i.e. uncovered points by type-1s must be covered by type-2 complements. Equivalently, ∪A_i ∪ [1,N]\(∩B_j) = [1,N], meaning (∩B_j) ∩ ([1,N] \ ∪A_i) = ∅, i.e. ∩B_j ⊆ ∪A_i.

So: we need to choose a subset of intervals as type-1 (call set P), and a subset as type-2 (set Q), disjoint sets, with ∩_{j∈Q} B_j ⊆ ∪_{i∈P} A_i.

We want to minimize |P| + |Q|.

Note if Q = ∅, need ∪_{P} = [1,N]. If P = ∅, need ∩_{Q} = ∅ (or Q = ∅ impossible unless N=0).

Interesting. Note that using intervals in Q as type-2 with intersection: adding more to Q makes the intersection smaller (easier condition) but costs more. Adding to P makes union bigger (easier) and costs.

Hmm, this is a general covering problem. Let's think about small answers.

Answer 1: ∃ interval [1,N] used as type 1 (P = {that}, Q = ∅: ∪ = [1,N]). Also P=∅, Q={single}: ∩B = B ≠ ∅ ⊆ ∪∅ = ∅ unless B = ∅, impossible. So answer 1 iff ∃ i with L_i=1,R_i=N.

Answer 2: possibilities:
- P with |P|=1, Q=∅: ∪ = [1,N] means single interval = [1,N] (that's answer 1).
- |P|=1, |Q|=1: need B_j ⊆ A_i, i≠j.
- |P|=2, Q=∅: two intervals cover [1,N].
- |P|=0, |Q|=2: two intervals with empty intersection.

Answer 3: |P|=1,|Q|=2: need B_j ∩ B_k ⊆ A_i (with i ∉ {j,k}), etc. |P|=2,|Q|=1: A_i ∪ A_k... need B_j ⊆ A_i ∪ A_k. |P|=3: three type-1 cover [1,N]. |P|=0,|Q|=3: three pairwise... intersection empty.

Hmm, so in general this is complex. But maybe there's a bound: answer is at most 3? Let's think.

Hmm, but consider: if achievable at all, is the answer ≤ 3? Consider many intervals all containing point 1 (so pairwise intersecting) but not containing point N. Then two type-2 never works (intersection non-empty... actually intersection of all contains 1). Two type-1 covering [1,N] requires one with R=N. Type1+type2 requires containment. Hmm. Suppose we have intervals all containing 1, pairwise incomparable (no containment), none with R = N. Then answer ≥ 3? With answer 3: |P|=2,|Q|=1: need B_j ⊆ A_i ∪ A_k. If A_i ∪ A_k = [1,N] then that's answer 2 (P=2). So consider A_i, A_k both containing 1, with union not [1,N] but B_j ⊆ A_i ∪ A_k for some third interval j. Since B_j contains 1 (all contain 1), and B_j ⊆ A_i ∪ A_k. Hmm, possible. E.g. N=5: A_1 = [1,3], A_2=[1,2], A_3 = [1,4]. Then A_2 ⊂ A_1 so containment gives answer 2. Let me design: intervals [1,3], [2,5]? contains... hmm.

Let's think about a potential -1 case with many intervals. E.g., N=5, intervals all equal to [1,3]: then type1 gives [1,3], type2 gives {4,5}. Two intervals: type1 [1,3] + type1 [1,3] = [1,3] ≠ all. type1 + type2: B=[1,3] ⊆ A=[1,3] yes! So cost 2 works. Hmm right.

OK let's think about when it's -1. It's -1 iff no subset works. Hmm.

Let me think about the problem from the perspective of the actual known solution. I'm fairly sure this is AtCoder problem "ABC 244 F"? Let me think... Actually I recall problem "AGC 048 B"? No.

Hmm, maybe I should think of an efficient algorithm rather than recall.

Let me think about the structure. We need ∩_{Q} B_j ⊆ ∪_P A_i.

Note: it's always at least as good to use fewer type-2 ops... but no: type-2 ops shrink the intersection which helps.

Alternative view: The uncovered set U = [1,N] \ ∪_P A_i must satisfy U ∩ ∩_Q B_j = ∅. Equivalently for each point p ∈ U, there is a j ∈ Q with p ∉ B_j.

Let's think about what's the minimal answer.

Key: Let's think about the case where answer is 3 or more. Hmm, maybe the answer can be large. Let's think of an example: N large, intervals that all contain the middle, e.g., intervals [c_i, d_i] all containing a common point, and none equal [1,N]. Then type-2 gives coverage of the outside parts. To cover [1,N]: we need type-1 intervals to cover [1,N] minus the intersection of the type-2 intervals.

Hmm, let's think: Suppose all intervals contain point m. Then any ∩_Q B_j ∋ m. So we need m ∈ ∪_P A_i, so P ≠ ∅ if Q ≠ ∅. Suppose we use one type-1 op with interval [L,R] ∋ m. Then need ∩_Q B_j ⊆ [L,R]. The type-2 intervals all contain m, so their intersection contains m. We need the intersection to be within [L,R]. Since all intervals contain m, intersection = [max L, min R]. Need max_{j∈Q} L_j ≥ L and min_{j∈Q} R_j ≤ R. So we need to pick Q with min R_j ≤ R and max L_j ≥ L. So minimal: pick the interval with the smallest R, call it R_min with interval [L_a, R_min]; pick interval with the largest L, L_max with [L_max, R_b]. If both in Q, intersection = [L_max, R_min] (need L_max ≤ R_min, true since both contain m). Need [L_max, R_min] ⊆ [L,R]: L_max ≥ L and R_min ≤ R. So cost 3 if there exists an interval [L,R] with L ≤ L_max and R ≥ R_min, where L_max = max L_i, R_min = min R_i (over all intervals, or over Q choices).

Hmm, but also |Q| could be larger to reduce the intersection... but here intersection is [max L, min R] over Q; taking more intervals makes it larger (more constrained), so we want fewer: |Q|=1 gives B_j itself. So |Q|=1: need B_j ⊆ [L,R], i.e. some interval inside another (answer 2 condition). |Q|=2: need the intersection ⊆ A_i.

So answer 3 in this scenario if there exist j,k,i with B_j ∩ B_k ⊆ A_i.

Hmm, so answers can grow. E.g., intervals forming a chain where each intersection needs many to be small enough... Let's think: Suppose intervals all contain m = 1 (all start at 1) — then max L = 1, intersection [1, min R]. Need A_i ⊇ [1, min R over Q]. So pick the smallest R interval: [L_a, R_min] where R_min = min R. Then we need type-1 interval A_i with L ≤ 1 and R ≥ R_min, i.e., L_i = 1, R_i ≥ R_min: that means A_i itself is a candidate; in particular the interval achieving R_min itself: [L_a, R_min] with L_a = 1: then B_j = A_i itself with |Q|=1... wait |Q|=1 needs B_j ⊆ A_i, which holds with equality using the same interval — but we need distinct intervals. Hmm, if M ≥ 2 with duplicates, fine.

Let's construct a hard case: intervals [1, r_i] for various r_i, all containing 1, plus we need... With P = {[1, R]}, Q = intervals with min R ≤ R... any interval with R_j ≤ R. If there's an interval other than the chosen one with R_j ≤ R, cost 2. So if there are two distinct intervals [1,r1], [1,r2] with r1 < r2, then type1 on [1,r2] + type2 on [1,r1] covers everything: cost 2. So to avoid, all intervals must be identical, or all have distinct... hmm if all intervals are [1, r] same, then type1 on it gives [1,r] ≠ [1,N] unless r=N; type2 gives complement. type1+type2 both on [1,r]: B ⊆ A: yes, cost 2. So fine.

Let's construct a case needing 3+: All intervals contain m=1 but... hmm.

Alternatively think of the problem in general terms: I think the answer is small (≤ 2 or 3) in general because of the following: 

Hmm, let's think about the "answer ≤ 3 if achievable" claim. Consider the minimal answer solution. Hmm.

Let me think about it differently. Let's define the problem: minimize |P| + |Q| s.t. ∩_Q B ⊆ ∪_P A.

Let me think about the structure of optimal solutions. Intuition: The type-1 ops must cover the extremes efficiently: to cover point 1 you need an interval containing 1 (type 1) or all type-2 ops must not contain 1... but type-2 op [L,R] doesn't contain 1 iff L = 1. Hmm.

Let me think about point 1 specifically. To cover point 1: either some type-1 op has L=1, or no type-2 op contains 1, i.e., all type-2 ops have L=1... wait, type-2 op [L',R'] covers point 1 iff L' ≠ 1. Hmm, so point 1 is covered by type-2 op iff L' ≥ 2.

OK here's another thought. Let me just think about an algorithm that's efficient and correct, maybe answering in general.

Let's think about it as: Let's fix the set Q of type-2 ops. Then the intersection I = ∩_{j∈Q} B_j is an interval [maxL, minR] (if nonempty; could be empty if disjoint). We need I ⊆ ∪_P A_i, with P being the remaining intervals (we can use any subset of remaining). Actually we could also use an interval in both? No.

Given I, the minimal |P| needed: cover interval I with fewest intervals from the set S = all intervals \ Q. Covering an interval by intervals (all intervals contain... hmm, not necessarily) with fewest: greedy — minimum number of intervals to cover [a,b] where each chosen interval must intersect... Standard: to cover [a,b] with intervals, greedy: start at a, pick interval with L ≤ a and max R; jump. But we need L ≤ a for the first (to cover point a). And the covering must be contiguous.

So the problem: choose Q to minimize |Q| + greedy_cover([maxL,minR], remaining).

This seems complex but maybe answer is bounded. Let's think about bounds: I believe the answer is at most... Hmm. Let's think about it: is the answer always ≤ 3? Let me try to construct a counterexample requiring 4.

Hmm, think of it this way. Suppose the answer is achievable. Let's think about what an optimal solution looks like.

Let me think about the structure: we need ∩_Q B ⊆ ∪_P A. Note that using type-2 ops is only useful if they reduce the intersection to something small and coverable. 

Claim: There's an optimal solution with |P| ≤ 3? Hmm, if |Q| = ∅ we need to cover [1,N] with type-1 intervals; the greedy gives possibly many. E.g., N=10^6, M=200000 intervals each of length... to cover [1,N] you could need many intervals. E.g., intervals [1,3],[3,5],[5,7],...: covering [1,N] needs many type-1 ops. But you could also use type-2 ops: e.g., type-2 on [1,3] covers [4,N]; type-2 on [3,5]... hmm.

Actually with type-2 ops covering the complement, you need very few! Let's see: to cover [1,N], take one type-1 op on interval A = [L,R] and type-2 ops on intervals B_1..B_k with ∩ B_j ⊆ A. If we take one type-2 op with L'=R' single point inside A? Then ∩B = that point ⊆ A: cost 2. That's the containment condition.

Hmm right so answer 2 covers a lot.

When is the answer 3+? Let's think: we need to not have any containment, not have two disjoint intervals, not have two type-1 covering [1,N], not have one interval = [1,N].

Let's think about intervals sorted: Since no containment: sorted by L, R must be strictly increasing too (if L_i ≤ L_j and i≠j then for no containment we need R_i < R_j; so both L and R strictly increase with sorting). Also no two disjoint: for any i<j, R_i ≥ L_j. Also no interval = [1,N]: so min L > 1 or max R < N... well, some interval could be [1,N] — excluded. Hmm, but no containment implies at most one interval has L=1 and at most one has R=N, and they can't both... hmm, if interval 1 = [1, r] and interval M = [l, N] with l > 1 and r < N: two type-1 cover [1,N] iff l ≤ r+1. So we need l ≥ r+2 for answer > 2. Hmm.

So: sorted intervals 1..M with L_1 < L_2 < ... < L_M and R_1 < R_2 < ... < R_M, and R_i ≥ L_{i+1} (overlap consecutive... actually need R_i ≥ L_j for all j > i, and since R increasing and L increasing, it suffices R_i ≥ L_{i+1}).

Also L_1 > 1 or R_M < N (no interval = [1,N]); actually more precisely no interval equals [1,N].

We need to cover point 1 and point N. Point 1 is in B_i (type-2 coverage) iff L_i ≥ 2. Point N is in B_i iff R_i ≤ N-1.

Hmm OK. Let's think about the answer 3 case: |P|=1, |Q|=2: B_j ∩ B_k ⊆ A_i. With sorted structure: B_j ∩ B_k = [max(L_j,L_k), min(R_j,R_k)] = [L_max, R_min] where WLOG j<k: [L_k, R_j]. Need ⊆ [L_i, R_i]: L_k ≥ L_i and R_j ≤ R_i. So need i < j < k (since L_i < L_k and R_j < R_i means j > i and k > j). So: there exist i < j < k with L_k ≥ L_i (true, i<k) and R_j ≤ R_i. But R_j < R_i requires j < i. Contradiction! Hmm, so |P|=1,|Q|=2 impossible under no-containment? Wait: need R_j ≤ R_i with j > i implies R_j > R_i (strictly increasing). So R_j ≤ R_i false. So indeed impossible. Interesting.

Wait, but I should double check the case analysis. Let's redo: no containment means for i≠j, neither A_i ⊆ A_j nor A_j ⊆ A_i. Sorted by L ascending, strictly increasing L (distinct) and then R strictly increasing too. Hmm, wait: if L_i < L_j and R_j ≤ R_i then A_j ⊆ A_i — containment. So no containment ⟹ L_i < L_j ⟹ R_i < R_j. Yes.

So under the "no answer ≤ 2" assumption, the intervals form a strictly increasing chain in both coordinates, plus consecutive overlapping (R_i ≥ L_{i+1}), plus no [1,N] interval, plus no two type-1 covering [1,N] (that's about pairs: A_i ∪ A_j = [1,N] requires L_i = 1 and R_j = N and (j ≤ i+1 or overlapping...). Since all overlap consecutive... hmm, A_i ∪ A_j = [1,N] with L_i=1, R_j=N requires L_j ≤ R_i + 1. Under no-containment, i ≠ j. If i=1 (L=1) and j=M (R=N): need L_M ≤ R_1 + 1.

Also |Q| ≥ 2 with disjointness excluded: all pairs intersect.

Now for answer 3, general: |P| + |Q| = 3. Options: (|P|=3, |Q|=0): three type-1 cover [1,N]: need L_i = 1 (so i=1, L_1=1), R_k = N (k=M, R_M=N), and the middle one to bridge: union = [1,R_1] ∪ [L_2,R_2] ∪ ... hmm, with intervals A_1 = [1,R_1], A_M = [L_M, N], and others. Union = [1,N] requires that the union is contiguous. Since A_1 contains 1 and A_M contains N. For contiguity: we need the union to be an interval. Consider all intervals: union of intervals; the union is contiguous iff for each "gap" it's covered. Hmm. Since sorted and overlapping consecutively (R_i ≥ L_{i+1})... wait but if we only choose a subset, the chosen ones may not be consecutive. Hmm, but consecutive overlapping in the full list means: if we choose A_1 and A_M and all in between, the union is contiguous. But if we skip some, e.g., choose A_1, A_3, A_M with R_1 < L_3 then gap.

Hmm, so (3,0): three type-1 covering [1,N] — possible in principle. Example: N=10, intervals: [1,3],[4,6],[7,10]. Check no containment: yes, strictly increasing. Consecutive overlap: R_1=3 < L_2=4 → they don't overlap! So condition "no two disjoint" fails: [1,3] and [4,6] are disjoint → then two type-2 ops cover everything: cost 2. Right. So in the "answer ≥ 3" case, all pairs overlap. Then A_1 ∪ A_M: if L_M ≤ R_1 + 1 then two type-1 cover [1,N] → answer 2. So L_M ≥ R_1 + 2.

So with all pairs overlapping and L_M ≥ R_1+2, plus no [1,N] interval.

Hmm, wait: all pairs overlapping means R_i ≥ L_j for all i<j, in particular R_1 ≥ L_M. Combined with L_M ≥ R_1 + 2 → contradiction! So under "answer ≥ 3": all pairs overlap AND L_1 = 1, R_M = N can't happen? Let's redo: if answer ≥ 3, then (|P|=3,Q=0) impossible, so it's not the case that three type-1 cover [1,N].

Let me reconsider. Under answer ≥ 3 assumption:
- No interval = [1,N] (answer 1 impossible).
- No containment (answer 2 with |P|=1,|Q|=1).
- No two type-1 covering [1,N]: i.e., no pair with L_i = 1, R_j = N, and union contiguous. Since sorted strictly: L_i = 1 only for i=1 (strictly increasing L, only one interval can have L=1... unless duplicates: with duplicates L_i = L_j, then A_i = A_j if same R... duplicates would be containment. So all intervals distinct with strictly increasing L and R). So L_1 = 1 possibly and R_M = N possibly.
- No two disjoint: R_i ≥ L_j for all i<j → R_1 ≥ L_M.

Now if L_1 = 1 and R_M = N: A_1 ∪ A_M = [1, R_1] ∪ [N... wait A_M = [L_M, N] and L_M ≤ R_1, so union = [1,N] → answer 2. So we must have L_1 ≥ 2 or R_M ≤ N-1 (which is the "no [1,N]" condition... no wait, L_1 ≥ 2 or R_M ≤ N-1 combined is exactly "no interval = [1,N]"? No: no interval = [1,N] means NOT (L_i = 1 and R_i = N) which under strict monotonicity means L_1 ≥ 2 or R_M ≤ N-1. Yes! since L_1 is the min L and R_M is the max R; if some interval has L=1 then it's A_1 so L_1 = 1; if some interval has R = N then R_M = N. So "no interval = [1,N]" ⟺ L_1 ≥ 2 or R_M ≤ N-1.)

Hmm OK so now: L_1 ≥ 2 means point 1 is not in any A_i. So point 1 must be covered by type-2 ops: A_i covers point 1 iff L_i ≥ 2, which is all of them. So all type-2 ops cover point 1 — fine, and we need at least one type-2 op (since no type-1 covers point 1). Similarly, if R_M ≤ N-1, point N is covered by all type-2 ops only, so we need at least one type-2 op.

So: under answer ≥ 3, we need Q ≠ ∅ (there's at least one type-2 op) and P... hmm.

Since all pairs of intervals overlap, any Q with |Q| ≥ 2 has nonempty intersection (all pairwise intersecting intervals on a line have a common point — Helly in 1D). So ∩_Q B_j = [max_{j∈Q} L_j, min_{j∈Q} R_j] ≠ ∅ and contains the common region.

We need ∩_Q B ⊆ ∪_P A. Since ∩_Q B is an interval [L', R'] with L' ≥ L_1 ≥ 2, R' ≤ R_M ≤ N-1 hmm not exactly but bounded by the Q intervals.

Hmm, so let's think: the minimum answer might be 3, 4, or more. Let's think about the case |P| = 1: need B_j∩B_k ⊆ A_i for some j,k ∉ {i}. As computed: with j<k, intersection = [L_k, R_j]. Need L_k ≥ L_i and R_j ≤ R_i. Since R_j ≤ R_i forces j < i (strict increase) and L_k ≥ L_i forces k > i. So j < i < k. That's possible! I made an error earlier. Let me redo: need R_j ≤ R_i with j ≠ i: since R strictly increasing, j < i. And L_k ≥ L_i with k ≠ i: k > i. And j ≠ k (satisfied). So we need intervals j < i < k with R_j ≤ R_i (auto since j<i) and L_k ≥ L_i (auto since k > i). Wait so ANY triple j < i < k works?! Let's check: B_j ∩ B_k = [max(L_j,L_k), min(R_j,R_k)] = [L_k, R_j] (since L_k > L_j and R_j < R_k). Need ⊆ A_i = [L_i, R_i]: L_k ≥ L_i ✓ (k>i), R_j ≤ R_i ✓ (j<i). So yes, B_j ∩ B_k ⊆ A_i automatically. But we need B_j ∩ B_k nonempty? No! We need the condition ∩_Q B ⊆ ∪_P A, which is vacuous if the intersection is empty. But wait — if B_j ∩ B_k = ∅, then two type-2 ops cover everything (answer 2). So in the answer≥3 case, they intersect, i.e., L_k ≤ R_j. Anyway the containment B_j ∩ B_k ⊆ A_i holds.

So: if M ≥ 3, and answer ≥ 3 conditions hold (no containment etc.), then take any i with 2 ≤ i ≤ M-1 (i.e., not the first or last), j = 1... wait, need j < i < k with j,k existing. If M ≥ 3, choose i = 2 (second), j = 1, k = 3: B_1 ∩ B_3 = [L_3, R_1] ⊆ [L_2, R_2] = A_2. So ops: type 2 on intervals 1 and 3, type 1 on interval 2 → covers everything! Cost 3.

Hold on, but that means answer ≤ 3 whenever M ≥ 3 and there's no containment... Wait, but we also need to handle M ≥ 3 with containment (answer 2 case) — fine. And M = 2: check answer 1, 2 conditions; else -1. And M = 1: answer 1 if interval = [1,N] else -1.

Hmm wait, but I assumed the sorted strict monotonicity which came from "no containment". Let me redo the whole thing more carefully, as a clean algorithm.

Let me restate: we want the minimum |P|+|Q| where P,Q disjoint subsets of indices, and ∩_{j∈Q} B_j ⊆ ∪_{i∈P} A_i.

Case answer 1: exists i with A_i = [1,N] → op i = 1.

Case answer 2: 
(i) exists i≠j with A_i ∪ A_j = [1,N] → both type 1.
(ii) exists i≠j with A_j ⊆ A_i → op i = 1, op j = 2.
(iii) exists i≠j with A_i ∩ A_j = ∅ → both type 2.

Case answer 3: exists distinct i,j,k with A_j ∩ A_k ⊆ A_i → op i = 1, ops j,k = 2. (Also other configs like |P|=2,|Q|=1: A_i ∪ A_k... hmm, or |P|=3,|Q|=0.)

Claim: If the answer is ≥ 4, then... hmm. Let's use the claim: if there exist three indices i<j<k, then type2 on j... wait let's use: for any i, and j<i, k>i: A_j ∩ A_k ⊆ A_i requires L_k ≥ L_i and R_j ≤ R_i. This holds when sorting is monotone. In general, with arbitrary intervals, we need: exists i,j,k distinct with [max(L_j,L_k), min(R_j,R_k)] ⊆ [L_i, R_i] (interpreting empty intersection as satisfying trivially — but empty intersection means answer 2 anyway).

Simplest sufficient condition for answer 3: exists i such that there are two other intervals both "inside-ish"... Hmm. Let's simplify: If there exist j ≠ k and i ∉ {j,k} with A_j ∩ A_k ⊆ A_i.

Simplest: if some interval A_i contains two other intervals A_j, A_k (j,k ≠ i): then A_j ∩ A_k ⊆ A_j ⊆ A_i. ✓. So answer ≤ 3 if some interval properly contains two others... but if it contains one other, that's answer 2 (case ii). So answer 3 arises when... hmm.

Alternatively: if two intervals are disjoint → answer 2. If some interval contains another → answer 2. So in the answer ≥ 3 case: intervals form an antichain (no containment) and pairwise intersecting. Then sorted: strictly increasing L and R, and R_i ≥ L_{i+1}. Then for any i with 1 < i < M... hmm we need i not first or last in the sorted order, and j<i, k>i in sorted order. That requires M ≥ 3. And then A_j ∩ A_k = [L_k, R_j] ⊆ [L_i, R_i] since L_i ≤ L_k... wait we need L_k ≥ L_i: yes since k > i. And R_j ≤ R_i: yes since j < i. So A_j ∩ A_k ⊆ A_i. ✓.

Hmm, but careful: if A_j ∩ A_k = ∅ (i.e., L_k > R_j), then answer 2 (case iii). So in the answer ≥ 3 case all pairs intersect, so [L_k, R_j] ≠ ∅ and it's ⊆ A_i. Great.

Therefore: answer ≤ 3 if M ≥ 3 and (no answer ≤ 2). Wait, but if M ≥ 3 we might have containment or disjointness → answer ≤ 2 anyway. So:

**If M ≥ 3, the answer is always ≤ 3.** Because: if no containment and no disjoint pair, we showed answer 3 achievable. If containment or disjoint pair, answer 2 (or 1). Hmm wait, but I need to double check the case analysis for "no containment": containment means A_j ⊆ A_i for some i≠j. If no containment at all, then sorting by L gives strictly increasing L (all L distinct), and R also strictly increasing. Then any middle element i works.

Hmm wait, one more check: the answer might be 3 but we should verify that answer 3 is truly minimal by checking answers 1 and 2 first. Fine.

And M ≤ 2: 
- M = 1: answer 1 if A_1 = [1,N], else -1.
- M = 2: check answer 1 (A_1 = [1,N] or A_2 = [1,N]) → 1; answer 2: (i) A_1 ∪ A_2 = [1,N], (ii) A_1 ⊆ A_2 or A_2 ⊆ A_1, (iii) A_1 ∩ A_2 = ∅ → 2; else -1.

Wait, but also for M=2 with answer 3 impossible. Right.

Hmm, hold on. Let me double check the claim "answer ≤ 3 when M ≥ 3" against sample 4 (M=2): intervals [1,3],[2,4]: answer 1? No. Answer 2: union [1,4] ≠ [1,5]; containment? no; disjoint? no. So -1 ✓.

Sample 3: M=2: [1,3],[2,5]: union = [1,5] ✓ → answer 2, ops "1 1" ✓.

Great.

But hold on — is answer ≤ 3 always when M ≥ 3? Let me test with a tricky example: N=5, M=3, intervals [1,3],[2,4],[3,5]. No containment (strictly increasing L and R), pairwise intersecting: [1,3]∩[2,4]=[2,3]≠∅, [2,4]∩[3,5]=[3,4], [1,3]∩[3,5]=[3,3]. Answer 1? no interval is [1,5]. Answer 2? unions: [1,3]∪[2,4]=[1,4]; [1,3]∪[3,5]=[1,5] ✓ → answer 2 with type1 on intervals 1 and 3. OK.

Another: N=100, M=3, intervals [1,50],[40,60],[55,100]. Answer 2 via 1 and 3. Fine.

Another: N=100, M=3: [2,50],[40,60],[55,99]. Answer 1: no. Answer 2: unions all < [1,100]; containment: no; disjoint: no. Answer 3: i=2 (middle), j=1, k=3: A_1 ∩ A_3 = [55, 50] = ∅! Wait L_3 = 55, R_1 = 50 → intersection empty. But then two type-2 ops cover everything: type2 on [2,50] covers [51,100], type2 on [55,99] covers [1,54]: union = [1,100] ✓. So answer 2. Right, consistent.

Hmm, wait: but I claimed all pairs intersect in the answer ≥3 case; here A_1 and A_3 are disjoint so answer 2. Consistent.

Now let me double check the claim "if no containment then sorted L strictly increasing and R strictly increasing". Suppose L_1 < L_2 and R_2 ≤ R_1: then A_2 ⊆ A_1, containment. So no containment ⟹ L_i < L_j ⟹ R_i < R_j. ✓. And all L distinct: if L_i = L_j (i≠j), then A_i ⊆ A_j or A_j ⊆ A_i (whichever R smaller) — containment. So no containment ⟹ all L distinct, all R distinct. ✓.

So algorithm:

1. Read N, M, intervals.
2. If there's an interval with L=1, R=N: output 1 and that op = 1, rest 0.
3. Else check answer 2 conditions:
   a. Containment: exists i≠j with A_j ⊆ A_i → op_i=1, op_j=2.
   b. Disjoint pair: A_i ∩ A_j = ∅ → op_i=op_j=2.
   c. Two type-1 covering: A_i ∪ A_j = [1,N] → op_i=op_j=1. This requires L_i=1, R_j=N, and (i covers from 1 and j to N and they connect): min(R_i, R_j) ≥ max(L_i,L_j) - 1... let's define: union = [1,N] iff L_i = 1, R_j = N, and (R_i ≥ L_j - 1 or R_j ≥ L_i - 1) i.e., the intervals intersect or are adjacent. Actually union of [1,R_i] and [L_j,N] = [1,N] iff L_j ≤ R_i + 1. Since L_i = 1, R_j = N: general condition for two intervals union = [1,N]: min L = 1, max R = N, and they overlap or touch: max(L_i,L_j) ≤ min(R_i,R_j)+1.
4. Else if M ≥ 3: answer 3: sort intervals; pick middle index i (sorted), j = first, k = last; ops: j,k → 2, i → 1.
   But careful: this needs to be correct. Let's verify: sorted by L. j = index 0, i = index 1, k = index 2 (any middle works, but let's use the second element as i? Need j < i < k in sorted order, so i can be any of indices 1..M-2, choose i = index 1 (second), j = index 0, k = index 2). Then A_0 ∩ A_2 ⊆ A_1: L_2 ≥ L_1 ✓ and R_0 ≤ R_1 ✓. So intersection ⊆ [L_1, R_1] = A_1. ✓ (also if intersection empty, condition still holds).
   Wait, we need A_j ∩ A_k ⊆ A_i, and we use ops: type 1 on i, type 2 on j and k. Coverage = A_i ∪ complement(A_j) ∪ complement(A_k) = A_i ∪ complement(A_j ∩ A_k) ⊇ A_i ∪ complement(A_i) = [1,N]. ✓
5. Else (M ≤ 2): -1.

Hmm, but wait: we also need to double-check the case M ≥ 3 but where answer might be... we need the minimum. We check answers 1, 2, then 3. Since answer ≤ 3 guaranteed for M ≥ 3, we're fine.

Hmm, but hold on. Is answer 2 check complete? Let's enumerate all |P|+|Q| = 2 configurations:
- |P|=2, |Q|=0: union of two type-1 = [1,N].
- |P|=1, |Q|=1: complement condition: ∩_{Q} B = B_j ⊆ A_i → containment.
- |P|=0, |Q|=2: B_i ∩ B_j = ∅ → disjoint.
That's all for cost 2 with M ≥ 2. ✓ And cost 1: |P|=1 (A_i=[1,N]) or |Q|=1 (B_i = ∅ impossible). ✓

Now, also, I should double check: for cost 2 with |P|=2, the condition is A_i ∪ A_j = [1,N] for some i≠j. Let's implement efficiently: find all intervals with L=1 and all with R=N. For each pair (i with L=1, j with R=N), i≠j, check L_j ≤ R_i + 1 (equivalently R_j ≥ L_i - 1, but L_i=1 so that's automatic... let's just check max(L_i,L_j) ≤ min(R_i,R_j) + 1). Hmm: with L_i = 1 and R_j = N: union = [1, max(R_i, ...)]... let's be careful: A_i = [1, R_i], A_j = [L_j, N]. Union covers [1,N] iff every point covered: points in [1, L_j - 1] covered by A_i iff R_i ≥ L_j - 1. Points in [L_j, R_i] covered by both or one. Points [R_i+1, N] covered by A_j iff L_j ≤ R_i + 1. So condition: R_i ≥ L_j - 1 and L_j ≤ R_i + 1 — these are the same condition: L_j ≤ R_i + 1. So union = [1,N] iff L_j ≤ R_i + 1. 

Efficient check: For each i with L_i = 1, we want to find j ≠ i with R_j = N and L_j ≤ R_i + 1. The minimum L_j among intervals with R_j = N: if that min is achieved by an index ≠ i, check it. Since there's exactly one interval with L=1 relevant... Let's handle: Let S1 = list of indices with L_i = 1, SN = list with R_i = N. If any interval is [1,N] we handled. Otherwise, for cost 2 case (a): pick i ∈ S1, j ∈ SN with i ≠ j and L_j ≤ R_i+1. To check: among SN, find the one with the smallest L_j (excluding index i if i ∈ SN). Simple approach: For each i ∈ S1 (there could be many), we check the best j. To be efficient: sort SN by L. Take the first two entries (or handle exclusion of i). Since S1 could be large... Let's just do: consider the candidate pairs. Alternative simpler approach:

Since we only need existence: Let's compute:
- Let a = index in S1 minimizing... hmm.

Actually simpler: for each i in S1, we need j ∈ SN \ {i} with L_j ≤ R_i + 1. Let's sort SN by L_j ascending: j1, j2, .... For a given i, the best is the first j in sorted order with j ≠ i. So check sorted[0] if index ≠ i, else sorted[1]. Since S1 can be up to M elements, but we only need to check a few i's. Actually, let's think: we want to find any pair. Take i0 = the element of S1 with maximum R_i (most permissive). Then check if there's j ∈ SN\{i0} with L_j ≤ R_{i0}+1. If sorted[0] index ≠ i0 → yes with that. Else check sorted[1] (if exists). Hmm, but if i0 doesn't work, could another i work? Another i' ∈ S1 with R_{i'} < R_{i0} has a more restrictive condition (L_j ≤ R_{i'}+1 ≤ R_{i0}+1), and the candidate j's are the same set minus a different index. Hmm, if sorted[0] index == i0 and sorted[1] fails, could i' work with j = sorted[1]? If sorted[1]'s L fails the condition for i0 it also fails for i' (since R_{i'} ≤ R_{i0}). And j=sorted[0] excluded only for i0; for i' ≠ sorted[0] index... but sorted[0] has L ≤ sorted[1]'s L, so if sorted[0] works for i0 (which it does, L_{sorted[0]} ≤ L_{sorted[1]} ≤ ...), hmm. Let me just reason: if there exists a valid pair (i,j), then let j* = the SN element with min L. Then L_{j*} ≤ L_j ≤ R_i + 1 for the valid pair. If i ≠ j*, then (i, j*) is valid. If i == j*, then we need another i' ∈ S1 with i' ≠ j*: i' ≠ j* means (i', j*) valid. Unless S1 = {j*} only, i.e., only one interval with L=1 and it's the same as j*. Then no pair among SN\... So: check pairs (i, j*) for all i ∈ S1, i ≠ j*, and (i0... ) hmm, plus pairs (i, j) where j ≠ j*: if (i,j) valid with j ≠ j*, then (i, j*) valid provided i ≠ j*. So the only check needed: for all i ∈ S1 with i ≠ j*: is L_{j*} ≤ R_i + 1? i.e., max over i ∈ S1\{j*} of R_i ≥ L_{j*} - 1. Plus, we should also consider symmetric: i with L=1 fixed... we covered. Also the case where j is not j*: covered by the above reduction. So:

Check: if S1 nonempty and SN nonempty:
  j* = argmin L in SN.
  Consider all i ∈ S1, i ≠ j*: need R_i ≥ L_{j*} - 1. Also consider i = j* (if j* ∈ S1, meaning that interval is [1,N] — but that's the answer-1 case, already excluded). So just check i ∈ S1 \ {j*}.

Hmm, but by symmetry we could also fix i and vary j. The above seems complete. Actually, simpler: the condition is symmetric-ish; let me just do: compute the max R among S1 excluding j*, and check ≥ L_{j*}-1. Good. But careful when S1 = {j*}: then skip.

Hmm, actually is that complete? Let's double check with example: intervals: A_1 = [1,5], A_2 = [4,10], N=10. S1 = {1}, SN = {2}, j* = 2, L_{j*} = 4, R_1 = 5 ≥ 3 ✓. So valid.

Another: A_1 = [1,3], A_2 = [5,10]: j*=2, L=5, R_1 = 3 ≥ 4? No → invalid. Correct (gap at 4).

OK. Now the containment check: exists i≠j with A_j ⊆ A_i. Sort by L ascending; for ties in L, sort by R descending? Standard: sort by L ascending, and for equal L, by R descending. Then check if R is non-increasing... hmm: A_j ⊆ A_i (i≠j) exists iff after sorting by (L asc, R desc), there exist consecutive... Actually simpler: A_j ⊆ A_i iff L_i ≤ L_j and R_j ≤ R_i. To check existence of such a pair with i≠j: sort by L ascending, R descending (for equal L, larger R first). Then scan and keep track of the minimum R so far. If at position p, R_p < minR_{<p}, then there's an earlier interval with L ≤ L_p and R ≥ R_p → containment (A_p ⊆ A_i). Yes that's the standard check.

Disjoint check: exists i≠j with R_i < L_j (or R_j < L_i). Sort by L: if for consecutive (in sorted-by-L order) ... hmm, disjoint means R_i < L_j for some pair. The best is: min over all R, and check if min R < max L over intervals other than that one. So: sort by L; find interval with smallest R; check if there's another interval with L > R_min. That is: max L over all except that interval > R_min. Since sorted by L, the max L is the last element; if that last element is not the min-R element, then check L_max > R_min. Otherwise, use the second-to-last max L. Simple.

Alternatively simpler approach: since M ≤ 200000, and we just need these checks, let's do:
- sort intervals by L.
- Compute for disjoint: let i_min_R = argmin R. Need max_{j ≠ i_minR} L_j > R_{i_minR}. Compute maxL1 = max L, maxL2 = second max L (or handle). Then check.

Hmm, actually disjoint condition: R_i < L_j means A_i and A_j disjoint. So: exists pair with R_i < L_j. Equivalent: min over pairs... Let's just compute: sorted by L ascending: L_1 ≤ L_2 ≤ ... ≤ L_M. Then A_i ∩ A_j = ∅ (for i<j) iff R_i < L_j. So check: min_{i} ... For each j, is there i<j with R_i < L_j? Equivalent to: for each j, min_{i<j} R_i < L_j. Compute prefix minima. Simple.

Also, hmm, careful: with sorted by L, if L_i = L_j then they intersect, fine.

Now the answer-3 case: sort by L ascending; take indices 0, 1, 2 (0-based) — i = index 1, j = 0, k = 2. Then A_0 ∩ A_2 ⊆ A_1? L_1 ≥ L_0, R_1 ≥ R_0... wait we need L_2 ≥ L_1 ✓ (sorted) and R_0 ≤ R_1 ✓ (since sorted by L ascending... no!). Hmm: sorted by L ascending doesn't guarantee R_0 ≤ R_1. But in the answer ≥3 branch we know there's no containment, so R is strictly increasing in sorted-by-L order. So yes R_0 < R_1 < R_2, and L_0 < L_1 < L_2. So A_0 ∩ A_2 = [L_2, R_0] ⊆ [L_1, R_1] = A_1 ✓.

But wait — what if M ≥ 3 but there IS containment (then answer 2 detected) or disjoint pair (answer 2). So in the answer-3 branch we know no containment and no disjoint pair. Good, so R strictly increasing holds.

Hmm, but careful with the answer-3 branch: we need i ≠ j, k. With M ≥ 3, indices 0,1,2 distinct ✓.

Let me now also handle M = 1 and M = 2 explicitly. For M ≤ 2, after checking answer 1 and answer 2 conditions, output -1.

Actually, the general algorithm: check answer 1, answer 2, then if M ≥ 3 answer 3, else -1.

Hmm wait, but let me reconsider whether the answer-2 condition (c) (two type-1 covering) is fully handled by my reduction. Let me re-derive: we need i ∈ S1 (L_i = 1), j ∈ SN (R_j = N), i ≠ j, and L_j ≤ R_i + 1. My reduction: let j* = argmin_{j ∈ SN} L_j. Claim: valid pair exists iff ∃ i ∈ S1, i ≠ j*, with L_{j*} ≤ R_i + 1... 

Proof: (⇐) obvious. (⇒) Suppose (i,j) valid. If i ≠ j*, then (i, j*) is valid since L_{j*} ≤ L_j ≤ R_i+1 ✓. If i = j*, then since (i,j) valid with i=j*, j ≠ i = j*, but j* has min L so L_{j*} ≤ L_j ≤ R_{j*}+1. Now we need another i' ∈ S1 \ {j*}... which may not exist. Hmm. So if S1 = {j*}, then the only interval with L=1 is the [1,N] interval — but that's the answer-1 case. Since we've excluded answer 1, S1 \ {j*}... hmm, not necessarily: j* might not be in S1 at all! j* ∈ SN. If j* ∈ S1 then A_{j*} = [1,N] → answer 1 (excluded). So in the branch where answer 1 is not possible, j* ∉ S1, so any i ∈ S1 satisfies i ≠ j*. So the check is: ∃ i ∈ S1 with L_{j*} ≤ R_i + 1, i.e., max_{i∈S1} R_i ≥ L_{j*} - 1. 

So in the branch (answer 1 not possible), the check is simply: S1 and SN both nonempty and max_{i ∈ S1} R_i + 1 ≥ min_{j ∈ SN} L_j.

Nice and simple. Let me double check with the example A_1=[1,3], A_2=[5,10]: max R over S1 = 3, min L over SN = 5. 3+1 = 4 < 5 → invalid ✓.

But wait, what about two intervals where neither has L=1 nor R=N? Then union can't be [1,N]. Right.

Hmm, but also |P|=2 could include... yes both must cover endpoints: A_i ∪ A_j = [1,N] requires point 1 covered (so one has L=1) and point N covered (so one has R=N). ✓

Now let's also double-check answer-2 containment case direction: op_i = 1 for the container A_i, op_j = 2 for the contained A_j. Coverage: A_i ∪ complement(A_j) ⊇ A_i ∪ complement(A_i) = [1,N] ✓.

And disjoint case: op_i = op_j = 2: complement(A_i) ∪ complement(A_j) = complement(A_i ∩ A_j) = [1,N] ✓.

Great.

Now let's also consider: could the answer be 2 in a configuration I haven't listed, e.g. using the same interval twice? No.

Edge: N=1. Then any interval [1,1] = [1,N] → answer 1.

Let me now write the code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m; R = [0]*m
    idx = 2
    ops = [0]*m
    # read
    Ls = list(map(int, data[2:2+2*m:2]))
    Rs = list(map(int, data[3:2+2*m:2]))
    # answer 1
    for i in range(m):
        if Ls[i] == 1 and Rs[i] == n:
            ops[i] = 1
            print(1)
            print(''.join(map(str, ops)))
            return
    # answer 2 checks
    # (a) containment
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    minR = None
    found_contain = -1
    for i in order:
        if minR is not None and Rs[i] < minR:
            found_contain = i  # container is some earlier index
            break
        if minR is None or Rs[i] < minR:
            minR = Rs[i]
    # need the container index
    ...
```

Careful: I need the container index i_container with A_j ⊆ A_i_container. When I break at element j = order[p] with Rs[j] < minR (min over previous), the container is any previous element with R ≥ R_j — that's the one achieving the min R (if minR ≥ R_j) — yes, the index achieving minR among previous. So store argmin.

Let me restructure:

```python
    # containment check
    order = sorted(range(m), key=lambda i: (Ls[i], -Rs[i]))
    best = None  # index achieving min R so far
    container = -1; contained = -1
    for i in order:
        if best is not None and Rs[i] < Rs[best]:
            container = best; contained = i
            break
        if best is None or Rs[i] < Rs[best]:
            best = i
```

Since sorted by L ascending, all previous have L ≤ L_i. If R_i < R_best then A_i ⊆ A_best ✓.

Then if containment found: ops[container]=1, ops[contained]=2, print 2.

Then disjoint check: sorted by L: for each j (in sorted order), if prefix min R < L_j → disjoint pair (i = argmin R in prefix, j). Let's compute:

```python
    best = None
    pair = None
    for i in order:
        if best is not None and Rs[best] < Ls[i]:
            pair = (best, i); break
        if best is None or Rs[i] < Rs[best]:
            best = i
```

Hmm, but careful: the prefix min should be over all previous elements including those with L > ... no, sorted by L ascending so all previous have L ≤ L_i. If R_best < L_i then A_best is entirely left of A_i → disjoint ✓. But actually we want any disjoint pair, and this check with prefix min R is exactly: exists i<j (in sorted order) with R_i < L_j. Correct.

Hmm, but note we should also consider: if no containment and M ≥ 3 → answer 3. But hold on — the answer-3 construction relies on sorted order with strictly increasing R which follows from no containment. Let me use the sorted-by-L order, take positions 0,1,2: j=order[0], i=order[1], k=order[2]. Then A_k ∩ A_j = [L_k, R_j] (nonempty or empty) ⊆ [L_i, R_i] since L_j ≤ L_i ≤ L_k and R_j ≤ R_i (from no containment, R_j < R_i). ✓

Hmm, one subtlety: if L_j = L_i then with no containment... if L_j = L_i then either R_j ≤ R_i (containment) — so with no containment, L_j < L_i strictly. Fine, but actually I only need L_k ≥ L_i and R_j ≤ R_i, which hold if R_j ≤ R_i. With no containment and j<i in sorted order: R_j < R_i ✓.

Then the two type-1 union check.

Order of checks: any order works since we just need the minimum and each check gives cost 2. But we must be careful to output the minimum cost correctly: check cost 1 first; then cost 2 (any of the three sub-checks); then cost 3 if M≥3; else -1.

Let me write the final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m; R = [0]*m
    pos = 2
    for i in range(m):
        L[i] = int(data[pos]); R[i] = int(data[pos+1]); pos += 2
    ops = [0]*m
    # cost 1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = 1
            sys.stdout.write("1\n" + ''.join(map(str, ops)) + "\n")
            return
    order = sorted(range(m), key=lambda i: (L[i], -R[i]))
    # cost 2, case containment
    best = None
    for p in range(m):
        i = order[p]
        if best is not None and R[i] < R[best]:
            ops[best] = 1
            ops[i] = 2
            sys.stdout.write("2\n" + ''.join(map(str, ops)) + "\n")
            return
        if best is None or R[i] < R[best]:
            best = i
    # cost 2, case disjoint
    best = None
    for p in range(m):
        i = order[p]
        if best is not None and R[best] < L[i]:
            ops[best] = 2
            ops[i] = 2
            sys.stdout.write("2\n" + ''.join(map(str, ops)) + "\n")
            return
        if best is None or R[i] < R[best]:
            best = i
    # cost 2, case two type-1 covering
    maxR1 = -1; minL_N = n+2
    has1 = False; hasN = False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1: maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minL_N: minL_N = L[i]
    if has1 and hasN and minL_N <= maxR1 + 1:
        # find such pair
        i1 = -1; j1 = -1
        for i in range(m):
            if L[i] == 1 and R[i] < n and (i1 == -1 or R[i] > R[i1]):
                i1 = i
        for i in range(m):
            if R[i] == n and L[i] > 1:
                if j1 == -1 or L[i] < L[j1]:
                    j1 = i
        # note: if i1 or j1 is -1 then the interval is [1,n], handled earlier
        ops[i1] = 1; ops[j1] = 1
        sys.stdout.write("2\n" + ''.join(map(str, ops)) + "\n")
        return
    # cost 3
    if m >= 3:
        i = order[1]; j = order[0]; k = order[2]
        ops[i] = 1; ops[j] = 2; ops[k] = 2
        sys.stdout.write("3\n" + ''.join(map(str, ops)) + "\n")
        return
    sys.stdout.write("-1\n")
```

Wait, in the two-type-1 case: since we already returned if some interval is [1,N] (cost 1), all intervals with L=1 have R<n and all with R=n have L>1. So i1 and j1 exist and are distinct. ✓ And need to verify the condition minL_N ≤ maxR1 + 1 with i1 = max R among L=1 intervals, j1 = min L among R=n intervals. Condition: L_{j1} ≤ R_{i1} + 1. ✓ That's the check.

Hmm, but careful about the case where the max R among L=1 intervals and min L among R=n intervals — the check "minL_N ≤ maxR1+1" uses those; correct per earlier reduction.

Wait, but earlier I derived the check using j* = argmin L over SN. Since intervals with R=n and L=1 would be [1,N] (excluded), minL_N over all SN is over intervals with L>1 too. Fine: j* = argmin L over SN; need L_{j*} ≤ R_i + 1 for some i ∈ S1 (all i ∈ S1 have i ≠ j*). So max_{i∈S1} R_i ≥ minL_N - 1 ⟺ minL_N ≤ maxR1 + 1 ✓.

Now let's double check the disjointness check ordering issue: I break out of the loop as soon as I find R[best] < L[i]. But `best` is the prefix min of R. Note that this finds a disjoint pair if one exists: A_i ∩ A_j = ∅ iff (after sorting by L) R_i < L_j for the appropriate order. Suppose a disjoint pair exists: (a,b) with R_a < L_b. In sorted order, a comes at or before b (if L_a < L_b, a comes first; if L_a = L_b impossible since R_a < L_b = L_a → R_a < L_a contradiction). So a appears before b in sorted order, so when processing b, prefix min R ≤ R_a < L_b → detected ✓.

Similarly for containment.

Now, the time complexity: sorting 200000 elements, fine. N up to 10^6 doesn't matter.

Hmm, wait. I should double check the claim more carefully: "if M ≥ 3 and no containment and no disjoint pair, then answer is exactly 3 (achievable)". We showed achievability of 3. And we've checked 1 and 2 are impossible. So answer is 3 ✓.

But hold on, is there a case where M ≥ 3 and the answer is not achievable but our algorithm says 3? No — we showed a valid construction. Let me re-verify the construction: ops: type 1 on A_i = A_{order[1]}, type 2 on A_j = A_{order[0]} and A_k = A_{order[2]}. Coverage = A_i ∪ (complement of A_j) ∪ (complement of A_k) = A_i ∪ complement(A_j ∩ A_k). Need this = [1,N] ⟺ A_j ∩ A_k ⊆ A_i. A_j ∩ A_k = [max(L_j,L_k), min(R_j,R_k)] = [L_k, R_j] (since sorted, L_k ≥ L_j, R_j ≤ R_k). Need [L_k, R_j] ⊆ [L_i, R_i]: L_k ≥ L_i ✓ (sorted ascending), R_j ≤ R_i ✓ (no containment, sorted). ✓ 

Hmm, but wait: R_j ≤ R_i requires no containment between j and i. Since j comes before i in sorted order, if R_j > R_i then A_i ⊆ A_j (as L_i ≤ L_j... hmm, need L_i ≤ L_j: yes j before i). So A_i ⊆ A_j would be containment → we'd have returned. So indeed R_j < R_i. ✓

Hmm, but careful: my containment check uses sorted order by (L asc, R desc) — for equal L. The argument "no containment ⟹ sorted by L implies R strictly increasing" holds regardless of tie-breaking. Let me double check with the tie-break: sorted by (L asc, R desc). Suppose there are two intervals with the same L, say L_a = L_b, R_a > R_b. Then A_b ⊆ A_a → containment detected? In sorted order, a comes before b (R desc), and when processing b, prefix min R ≤ R_a > R_b → detected ✓. Good.

Now let's also handle the potential issue: what if M ≥ 3 but there's a subtlety where answer 2 exists via containment but with i = j? Not possible.

Let me now test on samples.

Sample 1: N=5, M=4, intervals (2,4),(3,5),(1,4),(2,5).
Cost 1: none with L=1,R=5.
Sorted by (L asc, R desc): (1,4)[idx2], (2,5)[idx3], (2,4)[idx0], (3,5)[idx1].
Containment check: process idx2 (R=4): best=None→best=idx2. idx3 (R=5): 5 < 4? no → best stays idx2 (5 not < 4). idx0 (R=4): 4 < R[best]=4? no. best stays. idx1 (R=5): no. So no containment.
Disjoint check: same order. best=idx2 (R=4). idx3: R[best]=4 < L=2? no. update best? R[idx3]=5 not < 4. idx0 (L=2): 4 < 2? no. idx1 (L=3): 4 < 3? no. So no disjoint.
Two type-1: S1 = {idx2 (R=4)}, SN: R=5: idx1 (L=3), idx3 (L=2) → minL_N = 2. Check: 2 ≤ 4+1 ✓ → cost 2. i1 = argmax R among L=1 and R<5: idx2. j1 = argmin L among R=5, L>1: idx3 (L=2). ops[2]=1, ops[3]=1 → output "2\n0011". Is that valid? Type 1 on [1,4] and type 1 on [2,5] → union [1,5] ✓. 

Sample 2: N=5, M=4: (1,3),(1,5),(2,4),(3,5). Cost 1: idx1 has L=1,R=5 → output "1\n0100" ✓.

Sample 3: N=5, M=2: (1,3),(2,5). Cost 1: no. Containment: sorted: (1,3) idx0, (2,5) idx1. best=idx0 (R=3); idx1: 5<3? no. no containment. Disjoint: best=idx0 (R=3); idx1 L=2: 3<2? no. no disjoint. Two type-1: S1={idx0, R=3}, SN={idx1, L=2}. minL_N=2 ≤ 3+1 ✓ → cost 2, i1=idx0, j1=idx1 → ops "11" ✓ matches sample.

Sample 4: N=5, M=2: (1,3),(2,4). Cost1: no. Containment: sorted (1,3),(2,4): no. Disjoint: no. Two type-1: has1 (idx0), hasN (R=5)? none → no. M<3 → -1 ✓.

The algorithm matches all samples.

Hmm, wait. Let me reconsider whether the answer could be less than 3 in cases I haven't considered when M ≥ 3 — no, we check 1 and 2 exhaustively.

But hmm, hold on. Let me reconsider the problem statement: operations must each be one of the three, and each operation is applied once. Yes, that's what I modeled.

Wait, one thing: in operation 2, "if L_i ≤ j ≤ R_i does not hold, set x_j = 1" — yes, complement. ✓

Let me reconsider: are we sure that the order of operations doesn't matter? Setting x_j = 1 is monotone; the final x_j = 1 iff some operation covering j was performed. Order doesn't matter ✓.

Now let me reconsider whether there might be an issue with answer 2 case (b): containment where the contained interval equals the container (duplicate intervals). E.g., intervals [1,3],[1,3] with N=5: sorted by (L, -R): both same. Containment check: best = first (R=3); second: R=3 < 3? No → not detected! But A_2 ⊆ A_1 holds (equality), i ≠ j. So cost 2 achievable: type1 on [1,3] + type2 on [1,3] = covers [1,3] ∪ {4,5} = [1,5] ✓. My check fails to detect this!

Need to handle duplicates: containment with equality. Let's fix: in the containment check, use condition R[i] < R[best] OR (R[i] == R[best] and i != best)... but careful: with the sort by (L asc, R desc), equal R values in sorted order — if two intervals have the same (L,R) then they're duplicates → containment (equal sets). Also if L_i < L_j and R_i == R_j: then A_i = [L_i, R] ⊇ A_j = [L_j, R] — wait sorted by L ascending: i before j means L_i ≤ L_j and R_i ≥ R_j... hmm, with equal R and L_i < L_j: A_j ⊆ A_i, containment. In my loop: processing j (L_j > L_i, R_j = R_i): is R_j < R_best? R_best ≤ R_i = R_j → not less. So not detected! Bug.

So I should use condition: R[i] ≤ R[best] with the container being best, but only when i ≠ best (guaranteed since distinct positions). But careful: if R[i] == R[best] and L[i] ≥ L[best] (sorted), then A_i ⊆ A_best ✓ containment. So the condition should be R[i] ≤ R[best]! Because sorted by L ascending, all previous have L ≤ L_i, and if R_i ≤ R_best then A_i ⊆ A_best ✓.

Wait, but is that right? A_i ⊆ A_best iff L_best ≤ L_i and R_i ≤ R_best. Since sorted by L ascending, L_best ≤ L_i ✓. So if R_i ≤ R_best then containment. So the check condition is R[i] ≤ R[best]. Let me redo: 

```python
best = None
for i in order:
    if best is not None and R[i] <= R[best]:
        container = best; contained = i  # containment found
        break
    best = i
```
Hmm, but if R[i] == R[best] and it's a duplicate — that's fine, containment (equal). ✓

Similarly, the "no containment ⟹ R strictly increasing" claim now becomes: sorted by L ascending, R strictly increasing (else containment). ✓ (with equality being containment too).

Now with duplicates: e.g., [1,3],[1,3] and N=5: sorted: idx0, idx1. Containment: processing idx1: R=3 ≤ R[best]=3 ✓ → cost 2 with ops[0]=1, ops[1]=2. Output "2\n12". Valid: type1 [1,3] + type2 [1,3] → covers everything ✓.

Now, also the disjoint check: condition R[best] < L[i] — strict, correct for disjointness ✓.

Let me also re-examine: for the answer-3 branch we need no containment, which now means sorted R strictly increasing ✓.

Now let me reconsider the overall complexity and correctness once more.

Another potential subtlety in the two-type-1 check: I need i1 with L=1 and R<n, j1 with R=n and L>1 — these exist since no interval is [1,N] (we returned earlier). But wait, what if has1 and hasN are both true but only via the same interval... impossible: if an interval has L=1 and R=n it's [1,N] → returned. So S1 intervals all have R<n, SN intervals all have L>1, so i1 ≠ j1 ✓.

Let me write the final code cleanly.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m
    R = [0]*m
    for i in range(m):
        L[i] = int(data[2 + 2*i])
        R[i] = int(data[3 + 2*i])
    ops = [0]*m
    out = sys.stdout
    # cost 1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = 1
            out.write("1\n")
            out.write(''.join(map(str, ops)))
            out.write("\n")
            return
    order = sorted(range(m), key=lambda i: (L[i], -R[i]))
    # containment
    best = order[0]
    for p in range(1, m):
        i = order[p]
        if R[i] <= R[best]:
            ops[best] = 1
            ops[i] = 2
            out.write("2\n")
            out.write(''.join(map(str, ops)))
            out.write("\n")
            return
        best = i
    # disjoint
    best = order[0]
    for p in range(1, m):
        i = order[p]
        if R[best] < L[i]:
            ops[best] = 2
            ops[i] = 2
            out.write("2\n")
            out.write(''.join(map(str, ops)))
            out.write("\n")
            return
        if R[i] < R[best]:
            best = i
    # two type-1 cover
    maxR1 = -1
    minLN = n + 2
    has1 = False; hasN = False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1:
                maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minLN:
                minLN = L[i]
    if has1 and hasN and minLN <= maxR1 + 1:
        i1 = -1; j1 = -1
        for i in range(m):
            if L[i] == 1:
                if i1 == -1 or R[i] > R[i1]:
                    i1 = i
        for i in range(m):
            if R[i] == n:
                if j1 == -1 or L[i] < L[j1]:
                    j1 = i
        ops[i1] = 1; ops[j1] = 1
        out.write("2\n")
        out.write(''.join(map(str, ops)))
        out.write("\n")
        return
    if m >= 3:
        a = order[0]; b = order[1]; c = order[2]
        ops[b] = 1; ops[a] = 2; ops[c] = 2
        out.write("3\n")
        out.write(''.join(map(str, ops)))
        out.write("\n")
        return
    out.write("-1\n")

main()
```

Hmm, wait. Let me reconsider the two-type-1 detection once more with the condition minLN ≤ maxR1 + 1 and picking i1 = max R among L=1, j1 = min L among R=n. Is the pair (i1, j1) guaranteed to satisfy L_{j1} ≤ R_{i1} + 1? Yes: minLN ≤ maxR1+1 and L_{j1} = minLN, R_{i1} = maxR1 ✓.

But hmm — one more: is it possible that has1 and hasN but the interval with L=1 is [1,N]? No, excluded.

Now, let me reconsider: is the answer-2 condition list truly complete? Let me re-derive from scratch.

We need coverage of [1,N]. Cost 2 means two operations, both non-zero (cost 1 each). The four type combos: (1,1), (1,2), (2,1), (2,2).
- (1,1): A_i ∪ A_j = [1,N] ✓ handled.
- (1,2): A_i ∪ complement(A_j) = [1,N] ⟺ complement([1,N]\A_i) ⊇ ... ⟺ A_j ⊆ A_i ✓ handled.
- (2,1): same as above with roles swapped: A_i ⊆ A_j (i.e., containment) ✓ handled (symmetric).
- (2,2): complement(A_i) ∪ complement(A_j) = [1,N] ⟺ A_i ∩ A_j = ∅ ✓ handled.

Good.

Now cost 3: any config; we only need one. ✓

Hmm, but wait. I want to double check the claim "M ≥ 3 ⟹ answer ≤ 3" once more with a concrete tricky example where no containment and no disjoint pair and M=3: e.g., N=10, A_1=[3,5], A_2=[4,6], A_3=[5,7]. Check: containment? A_1=[3,5] vs A_2=[4,6]: neither contains. A_2 vs A_3: neither. A_1 vs A_3=[5,7]: [3,5] vs [5,7] — neither contains (L differ, R differ). Disjoint? All overlap at 5. So answer 3 branch: sorted by L: A_1, A_2, A_3. a=A_1 (type 2), b=A_2 (type 1), c=A_3 (type 2). Coverage: A_2 = [4,6] ∪ complement([3,5]) = {1,2,6,7,8,9,10} ∪ complement([5,7]) = {1,2,3,4,8,9,10}. Total: [4,6] ∪ {1,2,3,4,8,9,10} = {1,...,10} ✓ covers all. 

Another test: N=10, intervals [1,10] would be cost 1. Intervals [2,3],[4,5],[6,7]: disjoint pairs exist ([2,3] and [4,5]) → cost 2 with two type-2: complement([2,3]) = {1,4..10}, complement([4,5]) = {1,2,3,6,...,10} → union = everything except {4,5}∩{4,5} = {4,5}... wait: complement(A)∪complement(B) = complement(A∩B) = complement(∅) = [1,10] ✓.

Hmm, A=[2,3], B=[4,5] are disjoint ✓ so union of complements = everything ✓.

Now let me reconsider: what if M ≥ 3 and the answer is achievable only with cost 3 but my sorted-based selection of a,b,c hits an issue when there are ties in L? With no containment, sorted by L ascending, R strictly increasing → all L distinct. ✓ (Because if L_i = L_j, then one of R's is ≤, giving containment.)

Hmm, but with my containment check now using ≤, duplicates give containment ✓, and equal L with different R gives containment ✓.

Now performance: M up to 200000, all fine. The output string of M characters.

Reading input: using data[2+2*i] etc. — for m=200000, that's 400000 elements; fine. But a faster way: convert all to ints at once.

Let me also handle possible edge cases in reading (e.g., extra whitespace) — using split handles it.

One more consideration: what if M=1 and interval = [1,N]? handled. M=1, interval ≠ [1,N]: no containment loop (range(1,1) empty), no disjoint, two type-1: has1 maybe, hasN maybe, but need both — if interval is [1,x] with x<N, hasN false; if [x,N] with x>1, has1 false; if [1,N] handled. So falls to -1 ✓.

Let me also think about whether the answer could ever be 2 in the "two type-1" case where both intervals are the same index — no.

I think we're good. Let me also think about whether there might be an even cheaper approach I'm missing for cost 2 — e.g., using operation 0? No, that costs 0 but contributes nothing; cost 2 means two ops of cost 1.

Hmm, hold on. Wait. I want to reconsider the problem statement once more: "Operation 1: For each integer j with 1 ≤ j ≤ N, if L_i ≤ j ≤ R_i holds, set x_j = 1." Yes.

Let me now also double check the known answer for this problem... I have a feeling this is AtCoder ABC 231 F or similar, hmm. Actually, I now recall this might be "AtCoder Beginner Contest 246 F"? Not sure. Let me search memory: "Operation 0: Do nothing, cost 0. Operation 1: set x_j=1 in [L,R], cost 1. Operation 2: set x_j=1 outside [L,R], cost 1" — This is ARC 137 ... hmm, or ABC 234 Ex? I think it might be "AtCoder Regular Contest 137 C"? Not sure. Anyway, my derivation seems sound. Let me stress-test the logic mentally with a brute force in my head for small cases.

Brute force: for M up to 3, enumerate all 3^M assignments, check coverage, find min cost. Let's test some configurations.

Config: N=3, M=2: [1,2],[2,3]. Cost 1? no. Cost 2: containment? no. disjoint? no. two type-1: has1 (A_1, R=2), hasN (A_2, L=2): minLN=2 ≤ maxR1+1 = 3 ✓ → cost 2 with ops "11". Union = [1,3] ✓. Correct.

Config: N=4, M=2: [1,2],[3,4]. two type-1: maxR1 = 2, minLN = 3 ≤ 3 ✓ → cost 2 ✓.

Config: N=4, M=2: [1,2],[4,4]: maxR1=2, minLN=4 > 3 → not. containment? no. disjoint? [1,2] and [4,4] disjoint → cost 2, ops "22": complement([1,2])={3,4}, complement([4,4])={1,2,3} → union = all ✓. Correct.

Config: N=5, M=3: [1,3],[1,4],[1,5]? [1,5] is cost 1. 

Config: N=5, M=3: [2,4],[3,5],[2,3]. containment: [2,3] ⊆ [2,4] ✓ → cost 2. My check: sorted by (L,-R): [2,4] (idx0), [2,3] (idx2), [3,5] (idx1). Process idx0: best=idx0 (R=4). idx2: R=3 ≤ 4 ✓ → containment: ops[0]=1, ops[2]=2. Coverage: [2,4] ∪ complement([2,3]) = [2,4] ∪ {1,4,5} = all ✓.

Config where answer is 3: N=5, M=3: [2,4],[3,5],[2,3]? that had containment. Let's find: need no containment, no disjoint, no two type-1 cover, M=3. E.g., N=5: [2,3],[3,4],[4,5]. Check containment: sorted by L: [2,3],[3,4],[4,5] — strictly increasing R, no containment ✓. Disjoint: [2,3] and [3,4] overlap at 3; [2,3],[4,5] overlap at 4; [3,4],[4,5] overlap ✓. Two type-1: has1? none (L=2,3,4) → no. So answer 3: ops: a=[2,3] type2, b=[3,4] type1, c=[4,5] type2. Coverage: [3,4] ∪ complement([2,3])={1,4,5} ∪ complement([4,5])={1,2,3} = {1,2,3,4,5} ✓. Cost 3, and indeed cost 2 impossible: check all: containment no; disjoint no; two type-1 covering: no (no L=1); type1+type2 containment: no; type2+type2 disjoint: no. So 3 is minimal ✓.

Great, my solution seems right.

Hmm, but wait. I want to reconsider the case M ≥ 3 more carefully: what if M ≥ 3 but the three chosen intervals... we need distinct indices, and order[0], order[1], order[2] are distinct ✓.

One more: what if M ≥ 3 and there IS a disjoint pair — handled by cost 2. And containment — handled. Good.

Let me now also think: is it possible that answer is 3 but via a config where... doesn't matter, we just need min.

Let me write the final code with fast I/O.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m
    R = [0]*m
    for i in range(m):
        L[i] = int(data[2 + 2*i])
        R[i] = int(data[3 + 2*i])
    ops = bytearray(b'0'*m)  # store as bytes of '0'
    ...
```

Simpler: ops list of ints, then ''.join(map(str, ops)). For m=200000 that's fine.

Actually to be fast, I can build the string via a list of chars: ops = ['0']*m, then set ops[i]='1' etc.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m
    R = [0]*m
    p = 2
    for i in range(m):
        L[i] = int(data[p]); R[i] = int(data[p+1]); p += 2
    ops = ['0']*m

    def emit(cost):
        sys.stdout.write(str(cost) + "\n" + "".join(ops) + "\n")

    # cost 1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = '1'
            emit(1)
            return
    order = sorted(range(m), key=lambda i: (L[i], -R[i]))
    # containment
    best = order[0]
    for p2 in range(1, m):
        i = order[p2]
        if R[i] <= R[best]:
            ops[best] = '1'
            ops[i] = '2'
            emit(2)
            return
        best = i
    # disjoint
    best = order[0]
    for p2 in range(1, m):
        i = order[p2]
        if R[best] < L[i]:
            ops[best] = '2'
            ops[i] = '2'
            emit(2)
            return
        if R[i] < R[best]:
            best = i
    # two type-1
    maxR1 = -1; minLN = n+2; has1=False; hasN=False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1: maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minLN: minLN = L[i]
    if has1 and hasN and minLN <= maxR1 + 1:
        i1 = -1; j1 = -1
        for i in range(m):
            if L[i] == 1 and (i1 == -1 or R[i] > R[i1]): i1 = i
        for i in range(m):
            if R[i] == n and (j1 == -1 or L[i] < L[j1]): j1 = i
        ops[i1] = '1'; ops[j1] = '1'
        emit(2)
        return
    if m >= 3:
        a = order[0]; b = order[1]; c = order[2]
        ops[a] = '2'; ops[b] = '1'; ops[c] = '2'
        emit(3)
        return
    sys.stdout.write("-1\n")

main()
```

Wait, in the "two type-1" selection: i1 = the L=1 interval with max R — but if that interval is [1,N] we'd have returned already, so all L=1 intervals have R<n ✓, and j1 = R=n interval with min L (which has L>1) ✓, so i1 ≠ j1 ✓.

Hmm, one thing to double-check: in the containment loop, `best` is updated as the current minimum R; but should it be updated even when we don't break? Yes: `best = i` after the check (since R[i] > R[best] in that branch, best stays as min). Actually if R[i] > R[best], best should stay (it's still the min). But my code sets best = i unconditionally after the if! Let me check: 

```python
for p2 in range(1, m):
    i = order[p2]
    if R[i] <= R[best]:
        ... return
    best = i
```
Here we reach `best = i` only when R[i] > R[best], so best should remain the old one (with smaller R). Hmm! But actually it doesn't matter for correctness of the containment detection? Let's think: the condition is "exists previous element with R ≥ R_i". Using best = the last processed element instead of the min-R element would be wrong. Let's trace: sorted by L asc, R desc ties. Suppose intervals sorted R: 5, 3, 4. Process idx0 (R=5): best=idx0. idx1 (R=3): 3 ≤ 5 → containment detected (3 ⊆ 5 since L sorted) → return. So we return at the first decrease. Therefore, in the loop, whenever we don't return, R[i] > R[best] where best is the running min... Since we return at the first non-increase, the sequence processed so far is strictly decreasing?? No wait: we return as soon as R[i] <= R[best]. So if we continue, R[i] > R[best] always. And best is updated to i, which has R[i] > old R[best]. Then best is not the min anymore! E.g., R sequence: 5, 7, 3? Process idx0 (5): best=0. idx1 (7): 7 ≤ 5? no → best=1 (R=7). idx2 (3): 3 ≤ 7 → containment: A_2 ⊆ A_1 ✓ (L_2 ≥ L_1, R_2=3 ≤ 7) ✓ valid. But also A_2 ⊆ A_0. Either way valid. Hmm, so using best as the last element still gives a valid containment pair? Let's verify: when we detect R[i] <= R[best] with best being some earlier index, we have L_best ≤ L_i (sorted) and R_i ≤ R_best → A_i ⊆ A_best ✓. So it's always valid regardless of whether best is the min. 

But is the check still complete (does it detect all containments)? Suppose containment exists: A_i ⊆ A_j with i≠j, L_i ≥ L_j (sorted order, j before i... careful with ties). Hmm, let's think: the check detects a pair (best, i) where best is the previously-updated index (the last one that passed). Let's reason: the loop processes in sorted order; it returns at the first p where R[order[p]] ≤ R[best] where best is order of the last accepted... Hmm, let me re-examine. Actually let me just make best = running min properly to be safe:

```python
best = order[0]
minR = R[best]
for p2 in range(1, m):
    i = order[p2]
    if R[i] <= minR:
        # containment
        break
    minR = R[i]
    best = i
```
Here best tracks the min-R element seen so far. Since we only continue when R[i] > minR, best is indeed the min-R prefix element (and the last one achieving it). This is correct and detects: exists previous with R ≥ R_i.

Hmm, with sorted by L ascending and R descending for equal L: if L_i = L_j and R_i = R_j (duplicates), then processing i: minR ≤ R_j = R_i → detected ✓.

OK, and completeness: if any containment A_i ⊆ A_j exists (i≠j), then consider the first index (in sorted order) that violates the strictly-increasing R property... Let's think: the loop continues only while R values are strictly increasing in sorted order. If the sequence of R in sorted order is not strictly increasing, then at some point R[order[p]] ≤ R[order[p-1]] (or ≤ min). Actually if not strictly increasing, there's p with R[order[p]] ≤ R[order[p-1]], and minR before processing p is ≤ R[order[p-1]], hmm, need minR ≥ ... Let's see: minR after processing p-1 is the min of R over first p elements, which is ≤ R[order[p-1]]... that's the wrong direction. Hmm, we need: R[order[p]] ≤ minR to trigger. Suppose R sequence: 5, 3, 7, 6. Process: p1 (3): minR=5, 3 ≤ 5 → trigger at p1 ✓. So the trigger happens at the first decrease. So: the loop triggers iff the R-sequence in sorted order is not strictly increasing? Let's see: the loop maintains minR = R of prefix... Since it never triggers, all R are strictly increasing so minR = R[order[p-1]]. If at some p, R[order[p]] ≤ R[order[p-1]] = minR → trigger. So yes: triggers iff not strictly increasing ✓. And a containment exists iff not strictly increasing (given sorted by L asc: strictly increasing R ⟺ no containment). ✓ 

Good. So use minR version.

Now for the disjoint check similarly: we need prefix min R; let's track properly:

```python
best = order[0]; minR = R[best]
for p2 in range(1, m):
    i = order[p2]
    if minR < L[i]:
        # disjoint: A_best and A_i
        break
    if R[i] < minR:
        minR = R[i]; best = i
```
Detects iff exists disjoint pair ✓ (as argued: for the pair (a,b) with R_a < L_b, a comes before b in sorted order, so minR at b's turn ≤ R_a < L_b → trigger) ✓.

Hmm, careful: if a comes after b in sorted order (L_a > L_b) then R_a < L_b < L_a → R_a < L_a impossible. So a always comes before b ✓.

Now the code. Let me finalize.

Also, note that the containment check runs first; if it returns, fine. Otherwise no containment.

Let me write it:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = [0]*m
    R = [0]*m
    idx = 2
    for i in range(m):
        L[i] = int(data[idx]); R[i] = int(data[idx+1]); idx += 2
    ops = ['0'] * m

    # cost 1 check
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = '1'
            print(1)
            print(''.join(ops))
            return

    order = sorted(range(m), key=lambda i: (L[i], -R[i]))

    # containment check -> cost 2
    best = order[0]; minR = R[best]
    for k in range(1, m):
        i = order[k]
        if R[i] <= minR:
            ops[best] = '1'; ops[i] = '2'
            print(2); print(''.join(ops)); return
        if R[i] < minR:
            minR = R[i]; best = i

    # disjoint check -> cost 2
    best = order[0]; minR = R[best]
    for k in range(1, m):
        i = order[k]
        if minR < L[i]:
            ops[best] = '2'; ops[i] = '2'
            print(2); print(''.join(ops)); return
        if R[i] < minR:
            minR = R[i]; best = i

    # two type-1 covering -> cost 2
    maxR1 = -1; minLN = n + 2; has1 = False; hasN = False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1: maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minLN: minLN = L[i]
    if has1 and hasN and minLN <= maxR1 + 1:
        i1 = -1; j1 = -1
        for i in range(m):
            if L[i] == 1 and (i1 == -1 or R[i] > R[i1]):
                i1 = i
        for j in range(m):
            if R[j] == n and (j1 == -1 or L[j] < L[j1]):
                j1 = j
        ops[i1] = '1'; ops[j1] = '1'
        print(2); print(''.join(ops)); return

    if m >= 3:
        a = order[0]; b = order[1]; c = order[2]
        ops[a] = '2'; ops[b] = '1'; ops[c] = '2'
        print(3); print(''.join(ops)); return

    print(-1)

main()
```

Wait, in the containment loop the second condition `if R[i] < minR` is dead code after `if R[i] <= minR: return`. Since we return on ≤, we only continue when R[i] > minR, so minR stays the same and best stays. That's fine — best remains the first element which has the min R (since all subsequent are larger). Actually correct: if we never trigger, R is strictly increasing so the prefix min is always order[0]. So best = order[0] throughout. Fine, keep the code simple but it's harmless.

Hmm, but wait: there's a subtle issue with the containment: the container is `best` = order[0] and the contained is i. We need A_i ⊆ A_best: L_best ≤ L_i ✓ and R_i ≤ R_best ✓. Correct.

For the disjoint loop, `best` needs to be the argmin of R over the prefix — here we do update it. Correct.

Now let me consider performance: sorting 200k with a key lambda — fine (maybe 0.5s). Acceptable.

Potential edge: m = 0? Constraint says M ≥ 1.

Let me also double check reading when the input might have M lines but data length is 2+2M ✓.

Let me reconsider one more time whether answer 2 might be possible in a case where containment check's `best` choice matters... no.

Hmm, one more scenario to consider for completeness of the cost-2 check: what if i1 == j1 in the two-type-1 case? We argued impossible.

Let me also reconsider: is the "two type-1" condition perhaps subsumed by other checks in some cases? Doesn't matter.

Let me now think about whether there could be an issue where the minimum cost is 2 but requires a specific pair that my checks miss. I enumerated all combos for cost 2. The checks are exact characterizations:
- (1,1): ∃ i≠j: A_i ∪ A_j = [1,N]. My check: has1 & hasN & minLN ≤ maxR1+1. Let me re-verify equivalence. Suppose ∃ i≠j with A_i ∪ A_j = [1,N]. Then one of them contains 1: WLOG say L_i = 1 (could be both). And one contains N: R_j = N (or the same one). Cases:
  - If i ≠ j and L_i = 1, R_j = N: then i ∈ S1, j ∈ SN, and condition L_j ≤ R_i + 1 holds (derived earlier). Since no interval is [1,N], i has R<n and j has L>1, so i1 exists with R_{i1} ≥ R_i and j1 with L_{j1} ≤ L_j. So L_{j1} ≤ L_j ≤ R_i + 1 ≤ R_{i1} + 1 → minLN ≤ maxR1 + 1 ✓.
  - If the same interval has L=1 and R=N → that's [1,N] → cost 1, excluded.
  Conversely if minLN ≤ maxR1+1 with has1, hasN, then i1 ∈ S1 (L=1, R<n since not [1,N]), j1 ∈ SN (R=n, L>1), i1 ≠ j1, and L_{j1} = minLN ≤ maxR1 + 1 = R_{i1}+1 → A_{i1} ∪ A_{j1} = [1, R_{i1}] ∪ [L_{j1}, N] = [1,N] ✓ (since L_{j1} ≤ R_{i1}+1 means no gap) ✓.

Great.

I'm fairly confident. Let me write the final solution.

Actually hold on. Let me reconsider the case M ≥ 3 once more but where the containment check passes but with the container and contained being such that... it's fine.

Also let me reconsider: could the answer be 2 via a type-2 and type-1 where the type-2 interval is contained in the type-1 interval but they're the same interval index? Not allowed (each op once). Handled by requiring i ≠ j, which the containment check ensures (best ≠ i since different sorted positions) ✓.

One more potential issue: the containment check might return "best" as the container with ops[best]='1' and ops[i]='2'. But what if best == i? Impossible (different loop positions) ✓.

Final answer code below.

Let me write it with a faster parse:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    # L and R
    L = list(map(int, data[2::2]))
    R = list(map(int, data[3::2]))
    # careful: data[2::2] gives L_1, L_2, ... and data[3::2] gives R_1, R_2, ...
```
data[2] = L_1, data[3] = R_1, data[4] = L_2, data[5] = R_2... So data[2::2] = L_1, L_2, ... ✓ and data[3::2] = R_1, R_2, ... ✓ (assuming exactly 2+2M tokens). Good, that's faster.

Then L and R have length m each ✓.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = list(map(int, data[2:2+2*m:2]))
    R = list(map(int, data[3:3+2*m:2]))
    ops = ['0'] * m

    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = '1'
            sys.stdout.write("1\n" + "".join(ops) + "\n")
            return

    order = sorted(range(m), key=lambda i: (L[i], -R[i]))

    # containment
    best = order[0]
    for k in range(1, m):
        i = order[k]
        if R[i] <= R[best]:
            ops[best] = '1'; ops[i] = '2'
            sys.stdout.write("2\n" + "".join(ops) + "\n")
            return

    # disjoint
    best = order[0]; minR = R[best]
    for k in range(1, m):
        i = order[k]
        if minR < L[i]:
            ops[best] = '2'; ops[i] = '2'
            sys.stdout.write("2\n" + "".join(ops) + "\n")
            return
        if R[i] < minR:
            minR = R[i]; best = i
    ...
```

For the containment loop, using R[best] where best is only updated... let me just write it correctly:

```python
    best = order[0]
    for k in range(1, m):
        i = order[k]
        if R[i] <= R[best]:
            ops[best] = '1'; ops[i] = '2'
            ... return
        # R[i] > R[best]; best remains min (order[0] is min since increasing)
```
Since we return at the first non-increase, if we reach iteration k then all R values up to k-1 are strictly increasing, so min = R[best] = R[order[0]] ✓ and best = order[0] is the argmin ✓. So it's fine to not update best.

Alright. Writing final code.

double-check the output format: first line K, second line the M characters op_1...op_M. ✓

Let me write it.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = list(map(int, data[2:2+2*m:2]))
    R = list(map(int, data[3:3+2*m:2]))
    ops = ['0'] * m

    def finish(cost):
        sys.stdout.write(str(cost) + "\n" + "".join(ops) + "\n")

    # Operation cost 1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = '1'
            finish(1)
            return

    order = sorted(range(m), key=lambda i: (L[i], -R[i]))

    # cost 2: containment A_i subset A_j -> op j = 1, op i = 2
    best = order[0]
    for k in range(1, m):
        i = order[k]
        if R[i] <= R[best]:
            ops[best] = '1'
            ops[i] = '2'
            finish(2)
            return

    # cost 2: disjoint -> op = 2, 2
    best = order[0]
    minR = R[best]
    for k in range(1, m):
        i = order[k]
        if minR < L[i]:
            ops[best] = '2'
            ops[i] = '2'
            finish(2)
            return
        if R[i] < minR:
            minR = R[i]
            best = i

    # cost 2: two type-1 intervals covering [1,n]
    maxR1 = -1
    minLN = n + 2
    has1 = False
    hasN = False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1:
                maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minLN:
                minLN = L[i]
    if has1 and hasN and minLN <= maxR1 + 1:
        i1 = -1
        j1 = -1
        for i in range(m):
            if L[i] == 1 and (i1 < 0 or R[i] > R[i1]):
                i1 = i
        for i in range(m):
            if R[i] == n and (j1 < 0 or L[i] < L[j1]):
                j1 = i
        ops[i1] = '1'
        ops[j1] = '1'
        finish(2)
        return

    # cost 3 (only possible when m >= 3)
    if m >= 3:
        a = order[0]; b = order[1]; c = order[2]
        ops[a] = '2'
        ops[b] = '1'
        ops[c] = '2'
        finish(3)
        return

    sys.stdout.write("-1\n")

main()
```

I think this is correct. Let me trace sample 1 once more fully with the code:
N=5, M=4, L=[2,3,1,2], R=[4,5,4,5].
Cost 1: none (L=1 at idx2 with R=4≠5).
order: sorted by (L, -R): idx2 (1,4), idx3 (2,5), idx0 (2,4), idx1 (3,5). → order = [2,3,0,1].
Containment: best=order[0]=2 (R=4). k=1: i=3, R=5 ≤ 4? no. k=2: i=0, R=4 ≤ 4? YES → ops[2]='1', ops[0]='2' → output 2, "2010"? Let's see ops = ['2','0','1','0'] → "2010". Cost 2 with ops: op1 = 2 on [2,4], op3 = 1 on [1,4]. Coverage: complement([2,4]) = {1,5} ∪ [1,4] = [1,5] ✓. Valid, matches sample's answer pattern.

Good.

Now let me consider the possibility of a subtle issue: what if m ≥ 3 and answer 3 via my construction, but there's actually a cost-2 solution that I check... I check all cost-2 possibilities exhaustively before. ✓

One more consideration on reading: what if the input has trailing tokens or the L/R slicing is off due to formatting? data[2:2+2*m:2] — this starts at index 2, step 2, up to index 2+2m-1 → gives exactly m elements ✓. data[3:3+2*m:2] → indices 3,5,...,3+2(m-1)=2m+1 ✓ m elements ✓.

I'm confident. Final answer.
</thinking>

Looking at this problem, the key insight is that operation order doesn't matter — the final `x` is all-ones iff the chosen "covered sets" union to `[1,N]`.

If `P` = set of intervals used as op-1 (covering `[L,R]`) and `Q` = set used as op-2 (covering the complement), the condition is:

```
∪_{i∈P} A_i  ∪  complement(∩_{j∈Q} A_j) = [1,N]   ⟺   ∩_{j∈Q} A_j ⊆ ∪_{i∈P} A_i
```

So:
- **Cost 1**: some interval equals `[1,N]` (op-1 on it).
- **Cost 2** possibilities (all enumerated):
  - two op-1 intervals whose union is `[1,N]` (one has `L=1`, other has `R=N`, no gap),
  - op-1 on `A_j`, op-2 on `A_i` with `A_i ⊆ A_j` (containment),
  - two op-2 ops with disjoint intervals.
- **Cost 3**: if there's no containment, sorting by `L` gives strictly increasing `L` **and** `R`. Then for sorted positions `a<b<c`: `A_a ∩ A_c = [L_c, R_a] ⊆ [L_b, R_b] = A_b`, so op-2 on `A_a`, op-1 on `A_b`, op-2 on `A_c` always covers everything. Hence with `M ≥ 3` the answer is never more than 3.
- Otherwise (only `M ≤ 2` left) print `-1`.

Checks are done in O(M log M) via sorting.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    L = list(map(int, data[2:2+2*m:2]))
    R = list(map(int, data[3:3+2*m:2]))
    ops = ['0'] * m

    def finish(cost):
        sys.stdout.write(str(cost) + "\n" + "".join(ops) + "\n")

    # cost 1
    for i in range(m):
        if L[i] == 1 and R[i] == n:
            ops[i] = '1'
            finish(1)
            return

    order = sorted(range(m), key=lambda i: (L[i], -R[i]))

    # cost 2 : containment A_i subset of A_best  -> op_best=1, op_i=2
    best = order[0]
    for k in range(1, m):
        i = order[k]
        if R[i] <= R[best]:
            ops[best] = '1'
            ops[i] = '2'
            finish(2)
            return

    # cost 2 : disjoint pair -> both op 2
    best = order[0]
    minR = R[best]
    for k in range(1, m):
        i = order[k]
        if minR < L[i]:
            ops[best] = '2'
            ops[i] = '2'
            finish(2)
            return
        if R[i] < minR:
            minR = R[i]
            best = i

    # cost 2 : two op-1 intervals covering [1,n]
    maxR1 = -1
    minLN = n + 2
    has1 = False
    hasN = False
    for i in range(m):
        if L[i] == 1:
            has1 = True
            if R[i] > maxR1:
                maxR1 = R[i]
        if R[i] == n:
            hasN = True
            if L[i] < minLN:
                minLN = L[i]
    if has1 and hasN and minLN <= maxR1 + 1:
        i1 = -1
        j1 = -1
        for i in range(m):
            if L[i] == 1 and (i1 < 0 or R[i] > R[i1]):
                i1 = i
        for i in range(m):
            if R[i] == n and (j1 < 0 or L[i] < L[j1]):
                j1 = i
        ops[i1] = '1'
        ops[j1] = '1'
        finish(2)
        return

    # cost 3 (only possible when m >= 3)
    if m >= 3:
        a = order[0]; b = order[1]; c = order[2]
        ops[a] = '2'
        ops[b] = '1'
        ops[c] = '2'
        finish(3)
        return

    sys.stdout.write("-1\n")

main()
```