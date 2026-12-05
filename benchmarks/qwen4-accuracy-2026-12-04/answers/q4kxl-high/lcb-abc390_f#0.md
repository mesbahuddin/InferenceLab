<thinking>
We need to compute sum over all pairs (L,R) of f(L,R), where f(L,R) is the minimum number of "intervals" needed to erase all numbers on blackboard.

Let me think. The multiset S = {A_L,...,A_R}. We need to partition... actually operation: choose l ≤ r such that every integer from l through r appears at least once on the blackboard. Then erase all integers from l through r present on the blackboard.

So each operation removes all occurrences of values in an interval [l,r] where all values in [l,r] appear. So essentially, let T = set of distinct values present in S. The operations: each operation removes a contiguous range of values [l,r] ⊆ T (actually [l,r] must be a set of values all present, so [l,r] ⊆ T where T is the set of distinct values). Every value in T must be removed exactly once. So f(L,R) = minimum number of intervals covering... well, we need to partition T into intervals? Since each operation removes an interval of present values, and we must remove everything, the minimum number of operations equals the number of maximal "blocks" of consecutive integers in T? Wait, but intervals must be contiguous in integers. Since each value must be removed exactly once, and operations remove contiguous ranges of values, minimum number of operations = number of maximal runs of consecutive integers in the set T.

Hmm, but careful: overlapping intervals would be wasteful. Minimum number = number of connected components of T when considered as a set of integers where consecutive integers are connected. Yes.

So f(L,R) = number of maximal blocks of consecutive integers in the set of distinct values of A[L..R].

Equivalently, f(L,R) = number of distinct values v in the set such that v-1 is not in the set. I.e., count of v ∈ T with v-1 ∉ T.

So sum over L ≤ R of #{v ∈ T(L,R) : v-1 ∉ T(L,R)} = sum over v of #{(L,R) : v appears in A[L..R], and v-1 does not appear in A[L..R]}.

Hmm, that's a sum over N values v of counting pairs (L,R) where v occurs at least once and v-1 occurs zero times.

Alternatively: For each v, count pairs (L,R) with v present, minus pairs with both v and v-1 present... Actually #{v present, v-1 absent} = #{pairs where v present} - #{pairs where both present}. Hmm, that's still complex.

Alternative standard approach: f(L,R) counts "blocks". Let's think of it as: for each pair (v, v-1) with v ≥ 2, define indicator that L..R contains v but not v-1. Sum over all.

Let's define g(L,R) = number of v such that v appears in [L,R] and v-1 doesn't. Then answer = sum.

Approach: think of it as: for each L, scan R increasing and maintain count? As R increases, the set T grows. f(L,R) changes as we add A_R: the new value v = A_R is added. If v already in T, f doesn't change. Otherwise, f increases by 1 if v-1 ∉ T; if v-1 ∈ T then f increases by 1 (merging two blocks into one: we add v to end of block ending at v-1, so number of blocks stays same)... wait let's be careful: adding element v to set T. If v-1 ∈ T and v+1 ∈ T, then f unchanged (v merges two blocks into one, count decreases by 1, plus the new element... hmm). Let's compute: number of blocks = |T| - (number of adjacent pairs (v, v+1) both in T). Adding v: new |T| = |T|+1, new adjacency count = old + [v-1 ∈ T] + [v+1 ∈ T]. So Δf = 1 - [v-1∈T] - [v+1∈T].

So for each L, we can compute f(L,R) incrementally with a boolean array. Total O(N^2) — too slow for N=3e5.

We need something better.

Let's think about the standard approach for this problem (AtCoder ABC ...?). This looks like ARC/ABC problem. Let me recall: "Sum of f(L,R)" where f = number of blocks. Hmm.

Alternative counting: answer = Σ_v #{(L,R): v ∈ T(L,R), v-1 ∉ T(L,R)}.

Let's compute for fixed v ≥ 1 (with v-1 existing when v ≥ 2; for v=1, condition is just "1 appears"). Hmm, let's define B_v = positions where value v occurs. Condition: [L,R] contains at least one position with value v, and contains no position with value v-1.

Let's count pairs (L,R) containing at least one occurrence of v minus pairs containing at least one occurrence of v and at least one occurrence of v-1.

Count of pairs (L,R) containing at least one occurrence of value w: total pairs minus pairs containing none. If occurrences of w are at positions p_1<...<p_k, then pairs containing none = Σ gaps: (p_1 - 1)*(N - p_k) + Σ_{i} (p_{i+1}-p_i-1)*(p_{i+1}-p_i-1+1)/2 ... hmm, number of pairs (L,R) with L ≤ R within a gap of length m is m(m+1)/2. And pairs spanning: L ≤ p_1, R ≥ p_k → p_1 * (N - p_k + 1).

So #pairs containing w = N(N+1)/2 - [sum over gaps].

Now #pairs containing both v and v-1: need to count pairs (L,R) that contain at least one occurrence of v and at least one of v-1. That's harder but doable: Let occurrences of v-1 be at positions q_1<...<q_m, occurrences of v at p_1<...<p_k. Count pairs (L,R) with min p ≤ R... Standard: count pairs where L ≤ p_k and R ≥ p_1 and L ≤ q_m and R ≥ q_1: i.e., L ≤ min(p_k, q_m), R ≥ max(p_1, q_1), and R ≥ L. Hmm, need care: pair (L,R) with L ≤ R contains at least one occurrence of v iff L ≤ p_k and R ≥ p_1. Similarly for v-1: L ≤ q_m and R ≥ q_1. So both iff L ≤ min(p_k,q_m) and R ≥ max(p_1,q_1). Plus need L ≤ R which is automatic since L ≤ min ≤ max ≤ R? We need L ≤ R; since L ≤ p_k ≤ ... hmm, min(p_k,q_m) could be > max(p_1,q_1)? For example occurrences of v: position 5; occurrences of v-1: position 3. Then min(p_k,q_m) = min(5,3) = 3, max(p_1,q_1) = max(5,3) = 5. So L ≤ 3 and R ≥ 5, fine, L ≤ R automatically. In general, min(p_k,q_m) ≤ ... hmm, if v-1 occurs at position 10 and v occurs at position 3: min(3, 10) = 3, max(3, 10) = 10, so L ≤ 3, R ≥ 10. Fine. Generally min(p_k,q_m) ≤ max(p_1,q_1)? Suppose v occurs at 3 and 8, v-1 occurs at 5. p_k=8, q_m=5, min = 5. p_1 = 3, q_1 = 5, max = 5. min = max = 5. OK. In general min(p_k,q_m) ≥ p_1 and ≥ q_1 but ≤ max? Let's just say: count = min(p_k,q_m) * (N - max(p_1,q_1) + 1) when this is nonneg... Actually count of (L,R) with 1 ≤ L ≤ a and b ≤ R ≤ N is a*(N-b+1) if a ≥ b... but we need L ≤ R which holds if L ≤ a ≤ ... hmm need a ≤ b to guarantee. Let's just be careful: if a > b, then we'd double count pairs where L > R? No: the set of pairs with L ≤ a and R ≥ b, we need also L ≤ R. If a > b, some pairs with L ≤ a, R ≥ b might have L > R, e.g., L = a, R = b with a > b. So we'd need correction. But can a > b happen? a = min(p_k, q_m), b = max(p_1, q_1). Suppose b = p_1 (i.e., p_1 ≥ q_1). Then a = min(p_k,q_m) ≥ p_1 = b since p_k ≥ p_1. And a ≤ q_m... Hmm, a could be q_m < ... if q_m < p_1? Then a = q_m < p_1 = b. So a < b in that case. Otherwise a = p_k ≥ p_1 = b. So a ≥ b when b = p_1. Symmetric when b = q_1: a ≤ ... a = min(p_k, q_m) and q_m ≥ q_1 = b, p_k ≥ p_1. Hmm if b = q_1 ≥ p_1 and a = p_k, then p_k vs q_1: p_k could be < q_1 (if all occurrences of v are before all occurrences of v-1... but then b = q_1 > p_1). E.g., v at position 2, v-1 at position 7: a = min(2,7) = 2, b = max(2,7)=7, a<b. Good. Hmm let's think: is a > b possible? a > b means min(p_k,q_m) > max(p_1,q_1). WLOG suppose a = p_k > b. Then p_k > p_1 and p_k > q_1, and p_k ≤ q_m. So p_1 ≤ p_k ≤ q_m, and q_1 < p_k. Hmm, but q_1 < p_k ≤ q_m means there's an occurrence of v-1 at q_1 < p_k and one at q_m ≥ p_k... that's fine, no contradiction directly. Wait but also b = max(p_1,q_1) < p_k. And a = p_k ≤ q_m. Let's take concrete: v-1 at positions 3 and 8; v at positions 5. p_k = 5, q_m = 8, a = min(5,8) = 5. p_1 = 5, q_1 = 3, b = 5. a = b = 5. Fine.

Another: v at 1 and 9, v-1 at 5. a = min(9,5) = 5, b = max(1,5) = 5. Equal.

Try: v-1 at 2, v at 4 and 6. a = min(6, 2) = 2, b = max(4,2) = 4. a<b.

Hmm, could a > b? a = min(p_k,q_m), b = max(p_1,q_1). Suppose a = p_k and b = p_1. Then p_k > p_1 requires k ≥ 2. And p_k ≤ q_m. And p_1 > q_1. So we need q_1 < p_1 ≤ p_k ≤ q_m. So there's occurrence of v-1 at q_1 before p_1, and occurrence of v-1 at q_m ≥ p_k after all occurrences of v. That's consistent! E.g., v-1 at positions 1 and 10, v at positions 5 and 6. Then p_1=5,p_k=6,q_1=1,q_m=10. a = min(6,10)=6, b = max(5,1)=5. a=6 > b=5. So indeed a > b possible.

OK so counting both-present pairs is messier. Let's think differently.

Better approach: think of the "number of blocks" as a sum and use a different decomposition. Hmm.

Alternative approach: Let's think about the answer differently. Since answer = Σ_v #{(L,R): v ∈ T, v-1 ∉ T}.

Let's define for each v: C(v) = number of pairs (L,R) containing at least one v. And D(v) = number of pairs containing at least one v and at least one v-1. Then answer = Σ_v (C(v) - D(v)) for v from 1..N, and D(1) = 0.

Computing D(v) for all v efficiently: Hmm.

Alternatively, use a different characterization: f(L,R) = Σ_{v} [v ∈ T][v-1 ∉ T]. Hmm.

Alternatively, think about "block boundaries". Another idea: since consecutive-value adjacency only matters between v and v+1, maybe we can do a DP per L? Let's think about the total work.

Hmm, let me recall this problem. It's from AtCoder — I think it's ABC 353 F? Or "ABC 305"? Let me think: "Sum of f(L,R)" with the erasing operations... This might be ARC 148 or ABC 320... Hmm.

Actually let me think of a clean solution.

Key insight: f(L,R) = number of distinct values v in A[L..R] with v-1 ∉ A[L..R].

Alternative: f(L,R) = (number of distinct values) - (number of adjacent pairs). Hmm.

Let's think: answer = Σ_{L≤R} f(L,R).

Idea: For each pair (v, v+1)... Let's define an approach: process by "contribution of each occurrence".

Let me think about the counting formulation with "no occurrence of v-1 in [L,R]". For fixed v, the positions where v occurs: p_1<...<p_k. The complement regions (gaps) between consecutive occurrences. [L,R] contains v but not v-1 iff [L,R] intersects some occurrence block of v but avoids all occurrences of v-1.

Hmm, here's another approach: For fixed L, consider R increasing and maintain a structure. Actually there's a neat trick: define for each L, f(L,R) as R increases. The changes: Δf = 1 - [v-1 ∈ T] - [v+1 ∈ T] where v = A_R.

Hmm, sum over all L of that... For each position i with value v, we need: for how many L does it hold that when R = i, v-1 ∈ T(L, i-1) and/or v+1 ∈ T(L,i-1)? Note T(L,i-1) = set of values in A[L..i-1]. v-1 ∈ T(L,i-1) iff there exists an occurrence j < i of v-1 with j ≥ L. So the largest occurrence of v-1 before i, call it prev_{v-1}(i) = max{ j < i : A_j = v-1 }. Then v-1 ∈ T(L,i-1) iff L ≤ prev_{v-1}(i). Similarly for v+1.

Wait, but we need "v-1 ∈ T" at time of adding v. But careful: if v ∈ T already (duplicate), Δf = 0 as computed (since formula: adding v when already present... let's redo: formula Δf = 1 - [v-1∈T] - [v+1∈T] where T is the set before adding. If v ∈ T already, then... |T| unchanged, adjacency: [v-1 ∈ T] + [v+1 ∈ T] would be added but those adjacencies already existed since v ∈ T. So Δf = 0 - [v-1∈T] - [v+1∈T] + [v-1∈T] + [v+1∈T] = 0. Right, so we should handle: if v ∈ T(L,i-1) already, Δf = 0.

So f(L,R) = f(L,L-1) + Σ_{i=L}^{R} Δf_i(L) where Δf_i(L) = 0 if A_i ∈ T(L,i-1) else 1 - [prev_{A_i-1}(i) ≥ L] - [prev_{A_i+1}(i) ≥ L], where prev_x(i) = max index j<i with A_j = x (0 if none). Note: when v ∉ T, then [v-1 ∈ T] and [v+1 ∈ T]... fine.

Hmm, also f(L,L-1) = 0.

So answer = Σ_{i=1}^{N} Σ_{L ≤ i} Δf_i(L) * (number of R ≥ i)... wait no, f(L,R) = Σ_{i=L}^{R} Δf_i(L), so answer = Σ_{L≤R} Σ_{i=L}^{R} Δf_i(L) = Σ_i Σ_{L ≤ i} Δf_i(L) * #{R ≥ i} = Σ_i (N - i + 1) * Σ_{L≤i} Δf_i(L).

Wait that's not right either: for fixed i, L ranges 1..i, and R ranges i..N, and each combination (L,R) counted once with i in [L,R]. Yes, each triple (L,i,R) with L ≤ i ≤ R corresponds uniquely to pair (L,R) and i. So answer = Σ_i (N-i+1) * S_i where S_i = Σ_{L=1}^{i} Δf_i(L).

Now S_i: let v = A_i. Let a = prev_{v-1}(i) (0 if none), b = prev_{v+1}(i) (0 if none), and c = last occurrence of v before i (0 if none).

Case v ∉ T(L,i-1) means L > c. Then Δf_i(L) = 1 - [a ≥ L] - [b ≥ L].

For L ≤ c: Δf = 0.
For L in (c, i]: Δf = 1 - [a ≥ L] - [b ≥ L] = 1 if L > max(a,b), else 0 or ... careful: if a ≥ L then subtract 1; if b ≥ L subtract 1. But if both a ≥ L and b ≥ L, then Δf = -1?? That can't be. Hmm, wait: if v ∉ T and both v-1, v+1 ∈ T, then adding v merges two blocks into one: blocks count decreases by 1. E.g., T = {1,3}, blocks = 2. Add 2: T = {1,2,3}, blocks = 1. So Δf = -1. Yes! Right, Δf = 1 - 1 - 1 = -1. Correct.

Hmm OK. So S_i = Σ_{L=c+1}^{i} (1 - [a ≥ L] - [b ≥ L]) = (i - c) - max(0, min(i, a) - c) - max(0, min(i,b) - c) = (i-c) - max(0, a - c) - max(0, b - c) since a,b ≤ i-1 < i... but careful: a could be > c or ≤ c, etc.

So S_i = (i - c) - max(0, a-c) - max(0, b-c).

Wow, that's O(N) total! Let me verify with sample 1.

Sample 1: N=4, A = [1,3,1,4] (1-indexed).

For each v, need prev occurrences.

i=1: v=1, c = last occurrence of 1 before 1 = 0. a = prev_0(1) = 0 (value 0 doesn't exist). b = prev_2(1) = 0. S_1 = (1-0) - 0 - 0 = 1. Weight (N-i+1) = 4. Contribution 4.

i=2: v=3, c = 0 (no 3 before), a = prev_2(2) = 0, b = prev_4(2) = 0. S_2 = 2. Weight 3 → 6.

i=3: v=1, c = 1 (A_1 = 1). a = prev_0 = 0, b = prev_2(3) = 0. S_3 = (3-1) - max(0,0-1) - max(0,0-1) = 2. Weight 2 → 4.

i=4: v=4, c=0, a = prev_3(4) = 2, b = prev_5 = 0. S_4 = (4-0) - max(0, 2-0) - max(0, 0-0) = 4 - 2 = 2. Weight 1 → 2.

Total = 4 + 6 + 4 + 2 = 16. ✓ Matches sample 1!

Let me verify sample 2: N=5, A = [3,1,4,2,4].

i=1: v=3, c=0, a=prev_2(1)=0, b=prev_4(1)=0. S=1. Weight 5 → 5.
i=2: v=1, c=0, a=prev_0=0, b=prev_2(2)=0. S=2. Weight 4 → 8.
i=3: v=4, c=0, a=prev_3(3)=1, b=prev_5=0. S = 3 - max(0,1-0) - 0 = 3-1 = 2. Weight 3 → 6.
i=4: v=2, c=0, a=prev_1(4)=2, b=prev_3(4)=1. S = 4 - max(0,2) - max(0,1) = 4-2-1 = 1. Weight 2 → 2.
i=5: v=4, c=3, a=prev_3(5)=1, b=prev_5=0. S = (5-3) - max(0,1-3) - max(0,0-3) = 2 - 0 - 0 = 2. Weight 1 → 2.

Total = 5+8+6+2+2 = 23 ✓ Matches sample 2!

Let me check sample 3: N=10, A = [5,1,10,9,2,5,6,9,1,6].

Expected 129.

i=1: v=5, c=0, a=prev_4=0, b=prev_6=0. S=1. W=10 → 10.
i=2: v=1, c=0, a=prev_0=0, b=prev_2=0. S=2. W=9 → 18.
i=3: v=10, c=0, a=prev_9=0, b=prev_11=0. S=3. W=8 → 24.
i=4: v=9, c=0, a=prev_8=0, b=prev_10(4)=3. S = 4 - 0 - max(0,3-0)=4-3=1. W=7 → 7.
i=5: v=2, c=0, a=prev_1(5)=2, b=prev_3(5)=0. S = 5 - max(0,2) - 0 = 3. W=6 → 18.
i=6: v=5, c=1, a=prev_4=0, b=prev_6(6)=1. S = (6-1) - max(0,0-1) - max(0,1-1) = 5 - 0 - 0 = 5. W=5 → 25.
i=7: v=6, c=0, a=prev_5(7)=6, b=prev_7=0. S = 7 - max(0,6-0) - 0 = 7-6 = 1. W=4 → 4.
i=8: v=9, c=4, a=prev_8=0, b=prev_10(8)=3. S = (8-4) - max(0,0-4) - max(0,3-4) = 4. W=3 → 12.
i=9: v=1, c=2, a=0, b=prev_2(9)=5. S = (9-2) - 0 - max(0,5-2) = 7 - 3 = 4. W=2 → 8.
i=10: v=6, c=7, a=prev_5(10)=6, b=prev_7=0. S = (10-7) - max(0,6-7)=3 - 0 = 3 - 0 = 3. W=1 → 3.

Total = 10+18+24+7+18+25+4+12+8+3 = let's sum: 10+18=28, +24=52, +7=59, +18=77, +25=102, +4=106, +12=118, +8=126, +3=129. ✓

So the solution is straightforward. Now implement: maintain last occurrence arrays: last[x] = last index where x appeared (processed so far). For each i: v = A_i; c = last[v] (0 initially); a = last[v-1] if v-1 ≥ 1 else 0; b = last[v+1] if v+1 ≤ N else 0. Note: arrays updated as we go, so last[] holds max index < i. Then S_i = (i-c) - max(0, a-c) - max(0, b-c). Then answer += (N-i+1)*S_i. Then set last[v] = i.

Wait, one subtlety: careful about "prev_{v-1}(i)" — must be the last occurrence of value v-1 strictly before i, considering all positions, which is what last[] gives as we process in order. Yes.

Also need to double-check the case where a or b relates to v itself? No, v-1 ≠ v.

Also, what if v-1 = v? impossible.

Let me double check the derivation of Δf more carefully with a tricky example. Take A = [2, 1, 3] (N=3).

f(1,1) = {2} → 1 block. f(1,2) = {1,2} → 1 block. f(1,3) = {1,2,3} → 1 block. f(2,2)={1} → 1. f(2,3) = {1,3} → 2. f(3,3) = {3} → 1. Total = 1+1+1+1+2+1 = 7.

Now algorithm:
i=1: v=2, c=last[2]=0, a=last[1]=0, b=last[3]=0. S=1. W=3 → 3. last[2]=1.
i=2: v=1, c=last[1]=0, a=last[0]=0, b=last[2]=1. S = (2-0) - max(0,0-0) - max(0,1-0) = 2 - 0 - 1 = 1. W=2 → 2. last[1]=2.
i=3: v=3, c=last[3]=0, a=last[2]=1, b=last[4]=0. S = 3 - max(0,1) - 0 = 2. W=1 → 2.

Total = 3+2+2 = 7 ✓.

Another test: A = [1,3,2]? f: 
f(1,1)={1}:1. f(1,2)={1,3}:2. f(1,3)={1,2,3}:1. f(2,2)={3}:1. f(2,3)={2,3}:1. f(3,3)={2}:1. Total = 7.
Algorithm:
i=1: v=1, c=0, a=0, b=last[2]=0. S=1, W=3 → 3. last[1]=1.
i=2: v=3, c=0, a=last[2]=0, b=0. S=2, W=2 → 4. last[3]=2.
i=3: v=2, c=0, a=last[1]=1, b=last[3]=2. S = 3 - max(0,1-0) - max(0,2-0) = 3-1-2 = 0. W=1 → 0.
Total = 7 ✓.

Great.

Now, code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    last = [0]*(n+2)
    ans = 0
    for i in range(1, n+1):
        v = int(A[i-1])
        c = last[v]
        a = last[v-1] if v > 1 else 0
        b = last[v+1] if v < n else 0
        s = (i - c) - (a - c if a > c else 0) - (b - c if b > c else 0)
        ans += (n - i + 1) * s
        last[v] = i
    print(ans)
main()
```

Note v ≤ N per constraints, so v+1 ≤ N+1, index safe with last sized n+2. And v-1 ≥ 0; last[0] = 0 anyway so we can just use last[v-1] with v-1 ≥ 0 (index 0 valid). Actually last[v-1] when v=1 gives last[0]=0, fine. So simplify: a = last[v-1] (v-1 ≥ 0 always). b = last[v+1] if v+1 ≤ n else 0 — but since values ≤ n, last[v+1] where v+1 = n+1 requires array size n+2 → index n+1 valid. So just last = [0]*(n+2) and use last[v+1] directly.

Performance: N=3e5, loop is fine in Python.

Let me finalize with fast reading.

Edge: A_i ≤ N guaranteed.

Final code.
</thinking>

## Analysis

**Key observation:** Each operation erases all occurrences of a contiguous range of values that are all present. Since every value must be erased exactly once, the minimum number of operations equals the number of **maximal blocks of consecutive integers** in the set $T$ of distinct values in $A_L..A_R$.

Equivalently, $f(L,R) = \#\{v \in T : v-1 \notin T\}$, but more usefully we can build it incrementally.

**Incremental view:** Fix $L$ and increase $R$. When adding value $v = A_R$ into set $T$ (blocks count $= |T| - \#\{$adjacent pairs$\}$):
- if $v$ already in $T$: $\Delta f = 0$
- else: $\Delta f = 1 - [v-1 \in T] - [v+1 \in T]$ (can be $-1$ when $v$ merges two blocks)

Now $v-1 \in T(L,i-1)$ iff $L \le a$, where $a$ = last occurrence index of $v-1$ before $i$ (0 if none); similarly $b$ for $v+1$; and $v \in T(L,i-1)$ iff $L \le c$ ($c$ = last occurrence of $v$ before $i$).

So for index $i$, summing over all $L \le i$:
$$S_i = \sum_{L=c+1}^{i}\big(1-[a\ge L]-[b\ge L]\big) = (i-c) - \max(0,a-c) - \max(0,b-c)$$

Each triple $(L,i,R)$ with $L\le i\le R$ counts once, so:
$$\text{answer} = \sum_{i=1}^{N} (N-i+1)\cdot S_i$$

Verified on all three samples (16, 23, 129).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    ans = 0
    last = [0] * (n + 3)   # last[x] = last index (< i) where value x appeared, 0 if none
    for i in range(1, n + 1):
        v = int(data[i])
        c = last[v]
        a = last[v - 1] if v - 1 >= 0 else 0   # last occurrence of v-1
        b = last[v + 1]                        # last occurrence of v+1 (index always valid)
        s = (i - c)
        if a > c:
            s -= (a - c)
        if b > c:
            s -= (b - c)
        ans += (n - i + 1) * s
        last[v] = i
    sys.stdout.write(str(ans) + "\n")

main()
```