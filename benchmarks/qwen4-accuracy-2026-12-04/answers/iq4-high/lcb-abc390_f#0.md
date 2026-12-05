<thinking>
We need to compute sum over L,R of f(L,R), where f(L,R) is minimum number of operations to erase all integers, each operation erases a contiguous range of values [l,r] (all occurrences on the blackboard of values in that range).

Key insight: The minimum number of operations equals 1 + (number of "descents" in the sequence of distinct values in sorted order?) Let's think.

The distinct values in the subarray A[L..R], sorted: v_1 < v_2 < ... < v_k. Each operation erases a contiguous range of values. Actually, the minimum number of operations: each operation erases some set of values that forms a contiguous interval. The whole set of distinct values needs to be covered. Since after erasing values on the blackboard, but the values present are only the distinct values. Actually the operations can be overlapping? Let's think: we need to cover all distinct values v_1..v_k with contiguous intervals [l_i, r_i], and the minimum number of intervals such that their union contains all v_i... but wait, an operation requires every integer from l through r appears at least once on the blackboard — meaning the interval [l,r] must consist entirely of values present on the blackboard. So [l, r] must be exactly a union... hmm, [l,r] requires all integers l..r appear on the blackboard. So intervals must be within the set of present values. And all values in [l,r] present. So essentially, operations partition: we need intervals [l_1,r_1],...,[l_m,r_m] each of which consists of values all present in the multiset, and their union is exactly the set of distinct values, and they're disjoint? Not necessarily disjoint but union covers. Since intervals are contiguous, and covering a set of distinct values with contiguous intervals — the minimal number is the number of maximal contiguous runs in the sorted distinct value set.

Wait but careful: as we erase, some values disappear, so an interval must consist of values present at the time. But since we can do operations in any order, and erasing removes values, the constraint becomes ordering-dependent. However, the minimal count: we need to cover the set S of distinct values with intervals where each interval at time of operation consists only of remaining values. But we can order the operations: do the operations that are "outer" first? Hmm, actually consider S = {1,2,3}. Intervals: [1,3] as one operation. Fine, 1 operation. Consider S = {1,3}: intervals must be [1,1] and [3,3], or [1,3] but 2 must be present — it's not. So 2 operations.

In general, minimum number of operations = number of maximal runs of consecutive integers in sorted distinct values? Let's check: if S is a set of distinct values, split into maximal blocks of consecutive integers. Each block can be erased with one operation since all its values present at the time (blocks are disjoint, erasing one block doesn't remove values of others). So m = number of blocks suffices. Lower bound: any interval [l,r] used must be entirely inside S (since all of l..r must be present). Intervals inside S are contained in a single maximal block. So the union of intervals ⊆ union of blocks = S, and each interval covers only values within one block, so you need at least one interval per block (since every value must be erased, and each value belongs to a block). So minimum = number of maximal blocks.

Number of blocks = k - (number of pairs (v_i, v_{i+1}) consecutive, i.e., v_{i+1} = v_i + 1) where k = |S|.

So f(L,R) = (number of distinct values in A[L..R]) - (number of adjacent-value pairs (v, v+1) both present in A[L..R]).

So the sum = sum over all (L,R) of distinct count - sum over all v of (number of (L,R) with both v and v+1 present in A[L..R]).

First part: standard distinct count sum over all subarrays. Compute with: for each R, number of L such that A[L..R] contains distinct value... Actually sum of distinct counts over all subarrays = sum over each distinct value v of number of subarrays containing at least one occurrence of v. Standard approach: for each index i, let prev[i] = last index j < i with A[j] = A[i], next[i] = next index j > i with A[j] = A[i]. Number of subarrays where i is the first occurrence of A[i] = (i - prev[i]) * (next[i] - i). Sum gives distinct sum.

Second part: for each v from 1 to N-1, count pairs (L,R) with both v and v+1 present in A[L..R]. Let positions of v be p_1<...<p_a, positions of v+1 be q_1<...<q_b. Number of subarrays containing both = ... Let's compute: count = sum over pairs (occurrence of v, occurrence of v+1) forming minimal window... Alternative: total subarrays containing at least one v and at least one v+1. 

Compute: For each occurrence index of v+1 at position q, and... Hmm, a cleaner way: number of subarrays containing both values = (number of subarrays containing v) + (containing v+1) - (containing at least one of them). Hmm, inclusion-exclusion with "at least one of v, v+1" is harder.

Alternative: total pairs (L,R) with L ≤ R containing at least one v and at least one v+1 = sum over subarrays of [contains both]. Let's think differently: For each subarray, define it contains both iff max position among... Let's use: For subarrays [L,R], let's count subarrays containing both. Equivalent: total subarrays - subarrays missing v - subarrays missing v+1 + subarrays containing neither. Hmm, "containing neither" is a sum over pairs of gaps.

Better approach: For each R, count number of L such that [L,R] contains both v and v+1. Let lastv(R) = last occurrence of v at index ≤ R, lastv1(R) = last occurrence of v+1 ≤ R. Then [L,R] contains both iff L ≤ min(lastv(R), lastv1(R)). So count = min(lastv(R), lastv1(R)) if both exist else 0. With 1-indexed positions, count = min(...) (number of L from 1 to min).

So overall: for each v, we sweep R from 1..N maintaining last occurrence of v and v+1. That would be O(N * N) if done for each v separately. Instead: total work: For each v, we need sum over R of min(lastv(R), lastv1(R)). Total over all v: we can do it in O(N + total occurrences)? For each v, the sweep over R costs O(N) unless we skip R where nothing relevant happens. Between occurrences of v or v+1, the value min(lastv, lastv1) is constant, so we can jump. So per v, cost is O(occurrences of v + occurrences of v+1 + 1). Total cost O(sum of degrees) = O(2N) roughly. But also we need to handle the ranges between events.

Actually more carefully: For each v: list positions of v: P, positions of v+1: Q. We want sum over R=1..N of f(R) where f(R) = min(lastP(R), lastQ(R)) if both exist else 0. We can merge P and Q into a sorted list of events; between consecutive events, min stays constant; count length of segment times value. Implementation: iterate over merged positions; maintain lastp and lastq; after processing each event at position pos, the value minp = min(lastp, lastq) is valid for R from pos until the next event position - 1. So accumulate minp * (next_event - pos).

Total events across all v = sum over v of (|P_v| + |P_{v+1}|) ≤ 2N. Good.

Then answer = distinct_sum - pair_sum.

Let's verify with sample 1: A = 1 3 1 4, N=4.

Distinct counts sum: subarrays:
[1,1]:{1}=1
[1,2]:{1,3}=2
[1,3]:{1,3}=2
[1,4]:{1,3,4}=3
[2,2]:3 →1
[2,3]:{3,1}=2
[2,4]:{3,1,4}=3
[3,3]:1
[3,4]:{1,4}=2
[4,4]:1
Sum = 1+2+2+3+1+2+3+1+2+1 = 18.

Pair sum: v=1 with v+1=2: no 2's → 0. v=2,3: 3 present, 4 present: pairs (L,R) containing both 3 and 4: positions of 3: 2; positions of 4: 4. Subarrays containing both: L≤2, R≥4 → L∈{1,2}, R=4 → 2 subarrays. v=3 gives 2. Others: v=1&2: 0; v=2&3: 2 not present → 0; v=4&5: 5 not present → 0. So pair sum = 2. Answer = 18 - 2 = 16. ✓ Matches.

Let's check sample 2 quickly: A = 3 1 4 2 4, N=5. Expected 23.

Compute distinct sum: Let's do per-index first occurrence approach.
Indices 1..5: A = [3,1,4,2,4].
prev/next: index1 (3): prev=0, next=inf(6). count=(1-0)*(6-1)=5.
index2 (1): prev=0,next=6: (2)*(4)=8.
index3 (4): prev=0, next=5: (3)*(2)=6.
index4 (2): prev=0,next=6: (4)*(2)=8.
index5 (4): prev=3, next=6: (5-3)*(6-5)=2.
Total distinct = 5+8+6+8+2 = 29.

Pair sum: v=1&2: positions 1: [2], 2: [4]. Subarrays containing both: L≤2, R≥4: L∈{1,2}, R∈{4,5} → 2*2=4. Using formula: for each R, min(lastp, lastq): R=4: min(2,4)=2 → L∈{1,2}: 2. R=5: 2. Total 4. ✓
v=2&3: 3 at position 1, 2 at position 4. Subarrays containing both: R≥4, L≤1: R=4: min(1,4)=1; R=5: 1. Total 2.
v=3&4: 3 at 1, 4 at 3 and 5. R=3: min(1,3)=1; R=4: 1; R=5: 1. Total 3.
v=4&5: 5 not present → 0.
Pair sum = 4+2+3 = 9. Answer = 29-9 = 20. Hmm, expected 23. Let me recheck.

Hmm, that's a mismatch. Let me recompute f(L,R) manually maybe my formula is wrong.

A = 3 1 4 2 4.

Let's compute all f(L,R):
(1,1): {3} → 1
(1,2): {3,1} → distinct sorted: 1,3 → two blocks → 2
(1,3): {3,1,4} → 1,3,4 → blocks: {1},{3,4} → 2
(1,4): {3,1,4,2} → 1,2,3,4 → 1 block → 1
(1,5): {1,2,3,4} → 1
(2,2): {1} → 1
(2,3): {1,4} → 2
(2,4): {1,4,2} → 1,2,4 → 2
(2,5): {1,2,4} → 2
(3,3): {4} → 1
(3,4): {4,2} → 2
(3,5): {2,4} → 2
(4,4): {2} → 1
(4,5): {2,4} → 2
(5,5): {4} → 1

Sum: row1: 1+2+2+1+1 = 7; row2: 1+2+2+2 = 7; row3: 1+2+2 = 5; row4: 1+2 = 3; row5: 1. Total = 7+7+5+3+1 = 23. Good, matches expected 23.

Now my formula: distinct sum = 29, pair sum should be 29 - 23 = 6. Let me recompute pair sum. Pairs (v, v+1) both present: (1,2): present, count subarrays containing both. (2,3): both present. (3,4): both present. Let's count manually.

(1,2): 1 at position 2, 2 at position 4. Subarrays containing position 2 and 4: L≤2, R≥4 → L∈{1,2} (2 options), R∈{4,5} (2 options) → 4.

(2,3): 3 at position 1, 2 at position 4: L≤1, R≥4 → 1 * 2 = 2.

(3,4): 3 at position 1, 4 at positions 3,5: L≤1, R≥3 → 1 * 3 = 3.

Total = 9. Distinct sum 29 - 9 = 20 ≠ 23. So something's off — either distinct sum computation or my formula.

Let's recheck distinct sum with manual values. Distinct counts:
(1,1):1, (1,2):2, (1,3):3, (1,4):4, (1,5):4
(2,2):1, (2,3):2, (2,4):3, (2,5):3
(3,3):1, (3,4):2, (3,5):2
(4,4):1, (4,5):2
(5,5):1
Sum = (1+2+3+4+4) + (1+2+3+3) + (1+2+2) + (1+2) + 1 = 14 + 9 + 5 + 3 + 1 = 32.

Hmm my first-occurrence computation gave 29. Let me redo.

A = [3,1,4,2,4], 1-indexed.
For index 1 (value 3): prev[1] = 0, next[1] = 6 (no other 3). Subarrays where index 1 is first occurrence of value 3: L ∈ [1..1], R ∈ [1..5] → 5. Yes.
Index 2 (value 1): L ∈ [1,2], R ∈ [2,5] → 2*4 = 8. Yes.
Index 3 (value 4): prev = 0 (no earlier 4), next = 5. L ∈ [1,3], R ∈ [3,4] → 3*2 = 6.
Index 4 (value 2): prev=0, next=6: L ∈ [1,4], R ∈ [4,5] → 4*2 = 8.
Index 5 (value 4): prev = 3, next = 6: L ∈ [4,5], R ∈ [5,5] → 2*1 = 2.
Sum = 5+8+6+8+2 = 29.

Hmm, but manual sum is 32. Let me recount manual. Wait, the distinct count for a subarray counts distinct values. Let's recount each:

Subarray (1,3) = A[1..3] = 3,1,4 → distinct 3. Yes.
Subarray (1,4) = 3,1,4,2 → 4 distinct. Yes.
Subarray (1,5) = 3,1,4,2,4 → {3,1,4,2} → 4 distinct. Yes.
Row1 sum = 1+2+3+4+4 = 14.

Row 2: (2,2)=1 →1; (2,3)= {1,4} → 2; (2,4) = {1,4,2} → 3; (2,5) = {1,4,2} → 3. Sum = 9.
Row3: (3,3)=1; (3,4)={4,2}=2; (3,5)={4,2}=2 → 5.
Row4: (4,4)=1; (4,5)={2,4}=2 → 3.
Row5: 1.
Total 14+9+5+3+1 = 32.

Now via first-occurrence method: each subarray counted once by the first occurrence of each distinct value. Let's check: subarray (1,5) = 3,1,4,2,4. First occurrence indices: 3 at index 1, 1 at index 2, 4 at index 3, 2 at index 4. All four indices are in [1,5]. So it contributes to index1 (L=1≤1, R=5≥1 ✓ counted in index1's count: L∈[1,1],R∈[1,5] ✓), index2: L∈[1,2] includes 1, R∈[2,5] includes 5 ✓, index3: L∈[1,3] includes 1, R∈[3,4] — but R=5 is not in [3,4]! Wait next[3] = 5 means the next occurrence of 4 is at index 5, so for index 3 to be the first occurrence of value 4, we need R < 5, i.e., R ≤ 4. Indeed for subarray (1,5), the first occurrence of 4 is index 3, not index 5. So index 5's condition: L > 3 (so index 3 not included) — L ∈ [4,5], R ≥ 5. So index 5 with L=4, R=5: subarray (4,5). Correct.

So the first occurrence method: for index i, L ∈ (prev[i], i], R ∈ [i, next[i]). Index 3: L ∈ [1,3], R ∈ [3,4] → subarrays: L=1..3, R=3..4: 6 subarrays. Let's enumerate: (1,3),(1,4),(2,3),(2,4),(3,3),(3,4). Index 5: L ∈ [4,5], R ∈ [5,5]: (4,5),(5,5).

Total counted: 5+8+6+8+2 = 29 but should be 32. Let's check subarray (1,3): counted in index1 (yes, L=1≤1, R=3≤5), index2 (L=1 ≤2, R=3 ≥2 ✓), index3 (L=1≤3, R=3≤4 ✓). So contributes 3. Good.

Hmm let me recount via formula: number of (L,R) pairs where value set... Let's just directly count distinct sum by brute force mentally per L:

L=1: R=1:{3}=1; R=2:{3,1}=2; R=3:{3,1,4}=3; R=4:{3,1,4,2}=4; R=5:{...}=4. Sum 14.
L=2: R=2:1; R=3:2; R=4:3; R=5:3 → 9.
L=3: R=3:1; R=4:2; R=5:2 → 5.
L=4: R=4:1; R=5:2 → 3.
L=5: 1.
Total 32.

Now formula: count for index i = (i - prev[i]) * (next[i] - i) where prev[i] is last index < i with same value (0 if none) and next[i] is first index > i with same value (N+1 if none).

Index 1, value 3: prev=0, next=6 → 1*5 = 5. Subarrays: L=1, R=1..5. That's 5: (1,1),(1,2),(1,3),(1,4),(1,5). In each, index 1 is the first occurrence of 3. ✓ 5.
Index 2, value 1: prev=0, next=6 → 2*4=8: L∈{1,2}, R∈{2,3,4,5} → 8 subarrays: (1,2),(1,3),(1,4),(1,5),(2,2),(2,3),(2,4),(2,5). ✓ 8.
Index 3, value 4: prev=0, next=5 → 3*2 = 6: L∈{1,2,3}, R∈{3,4} → 6. ✓
Index 4, value 2: prev=0, next=6 → 4*2 = 8: L∈{1,2,3,4}, R∈{4,5} → 8. ✓
Index 5, value 4: prev=3, next=6 → 2*1 = 2. ✓

Total 29. But brute force says 32. Let me count total contributions per subarray:
(1,1): values {3}. First occurrence index: 1. Counted once.
(1,2): {3,1} → indices 1,2 → twice.
(1,3): indices 1,2,3 → 3.
(1,4): 1,2,3,4 → 4.
(1,5): 1,2,3,4 → 4 (value 4 first at index 3).
Row 1 total 14 ✓.

Row2: (2,2): {1} index2 → 1. (2,3): {1,4} indices 2,3 → 2. (2,4): {1,4,2} → indices 2,3,4 → 3. (2,5): {1,4,2} → 3. Row 2 total 9 ✓.

Row3: (3,3): index3 → 1. (3,4): {4,2} → indices 3,4 → 2. (3,5): {4,2} → indices 3,4 → 2. Row total 5 ✓.

Row4: (4,4): 1. (4,5): {2,4} → indices 4,5 → 2. Row total 3 ✓.
Row5: (5,5): index5 → 1.

Total 32.

Now count how many times each subarray appears in the sum by index:
Index1 contributes to (1,1),(1,2),(1,3),(1,4),(1,5) → 5 subarrays.
Index2 contributes to (1,2),(2,2),(1,3),(2,3),(1,4),(2,4),(1,5),(2,5) → 8.
Index3 contributes to (1,3),(2,3),(3,3),(1,4),(2,4),(3,4) → 6.
Index4 contributes to (1,4),(2,4),(3,4),(4,4),(1,5),(2,5),(3,5),(4,5) → 8.
Index5 contributes to (4,5),(5,5) → 2.

Total 29. Now which subarrays counted with multiplicity? (1,3): from index1, index2, index3 → 3 times. Hmm (1,3) should be counted 3 times: distinct = 3 ✓.

Let's total by subarray: 
(1,1): index1 → 1 ✓
(1,2): index1, index2 → 2 ✓
(1,3): index1,2,3 → 3 ✓
(1,4): index1,2,3,4 → 4 ✓
(1,5): index1,2,3,4 → 4 ✓ — wait index3 contributes R ∈ [3,4], so (1,5) doesn't include index3! And index5 contributes only (4,5),(5,5). So (1,5) is counted by indices 1,2,4 → 3 times, but distinct count is 4! 

Hmm: (1,5) = 3,1,4,2,4. Distinct = {3,1,4,2} = 4 values. First occurrence index of each: 3→1, 1→2, 4→3, 2→4. So index 3 should be counted for (1,5). But my condition said R ∈ [i, next[i]) = [3,5) = {3,4}, excluding R=5 because next occurrence of 4 is at index 5. The rule "i is the first occurrence in [L,R]" requires L ≤ i and i is first: i.e., no other occurrence of same value in [L,R]. For R=5, [1,5] contains 4 at index 3 and 5, so index 3 is first occurrence of 4 in [1,5]. Index 5 is not. So (1,5) counts index 3, not index 5.

The condition should be: L ∈ (prev[i], i] and R ∈ [i, next[i])? For index 3, R must be < next[3]=5, i.e., R ≤ 4 — that's wrong. The condition is R ≥ i and R < next[i] OR ... hmm. Let me redo: index i is the first occurrence of its value in [L,R] iff L > prev[i] (no earlier occurrence within [L,R]... precisely no occurrence in [L, i-1], i.e., L > prev[i]) and no occurrence in [i+1, R], i.e., R < next[i]. So for (1,5) with i=3: L=1 > prev[3]=0 ✓, R=5 < next[3]=5? No, 5 is not < 5. Hmm but the occurrence at index 5 means index 3 is not the... wait, index 3 IS the first occurrence in [1,5] among {3,5}. The condition for index i to be first: no occurrence in [L, i-1] and... index 5's existence doesn't matter for index 3 being first — but then index 5 is not first. So the counting scheme: each subarray counted once for each distinct value using its first occurrence index. For value 4 in subarray [1,5], first occurrence is index 3. Condition: L ≤ 3 < R... the first occurrence is index 3 requires no 4 in [L,2] (L > prev[3]=0, so L ∈ {1,2,3}) and R ≥ 3. There's no upper bound needed! I mixed up: the upper bound is needed to ensure that index i is the FIRST occurrence, not to prevent double counting. Wait, but then index 5 also satisfies: L ∈ (prev[5], 5] = (3,5] = {4,5}, R ≥ 5 → R=5. So both index 3 (L∈{1,2,3}, R∈[3,N]) and index 5 (L∈{4,5}, R=5) satisfy conditions, and for subarray (1,5), L=1 which is only in index3's range → counted once. For subarray (4,5): L=4 ∈ (3,5] → index 5 counted; index 3 requires L>3 → not counted. Great, so condition is L ∈ (prev[i], i], R ∈ [i, N]. No upper bound! I made an error.

So the correct count = (i - prev[i]) * (N - i + 1). Let's verify: index1: 1*5=5. index2: 2*4=8. index3: 3*3=9. index4: 4*2=8. index5: 2*1=2. Total = 5+8+9+8+2 = 32 ✓. 

So distinct_sum = sum over i of (i - prev[i]) * (N - i + 1).

Alternatively use next: (i - prev[i])*(next[i]-i) counts each subarray... no. Use the correct formula.

Now answer = 32 - pair_sum. Expected 23, so pair_sum = 9. And I computed pair_sum = 9 ✓. 

So answer = distinct_sum - pair_sum works: 32 - 9 = 23 ✓.

Let's verify sample 3 mentally? Trust it.

Now let's code it efficiently for N = 3e5 in Python.

Implementation:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    # distinct sum
    last = [0]*(n+2)
    total = 0
    for i in range(1, n+1):
        v = A[i-1]
        total += (i - last[v]) * (n - i + 1)
        last[v] = i
    # pair sum
    # positions lists
    from collections import defaultdict
    pos = [[] for _ in range(n+2)]
    for i in range(1, n+1):
        pos[A[i-1]].append(i)
    pair = 0
    for v in range(1, n+1):
        P = pos[v]
        if not P: continue
        Q = pos[v+1]
        if not Q: continue
        # merge
        i = 0; j = 0
        lastp = 0; lastq = 0
        np_, nq_ = len(P), len(Q)
        while i < np_ and j < nq_:
            # advance to the next event
            if P[i] < Q[j]:
                cur = P[i]; nxt = Q[j]
                lastp = P[i]; i += 1
            elif Q[j] < P[i]:
                cur = Q[j]; nxt = P[i]
                lastq = Q[j]; j += 1
            else:
                cur = P[i]; nxt = Q[j]  # can't happen since distinct positions
                lastp = P[i]; lastq = Q[j]; i+=1; j+=1
            m = lastp if lastp < lastq else lastq
            if m > 0:
                # valid for R in [cur, nxt-1]
                pair += m * (nxt - cur)
        # remaining: after exhausting one list, min stays 0 (since one of lastp/lastq is 0)
        # Actually if only one list is exhausted, the other has 0 entries so min = 0 forever. Correct.
    print(total - pair)
main()
```

Wait careful: when both lists exist, after processing events one list may be exhausted while the other still has entries — then min(lastp,lastq) = 0 for all subsequent R, contributing 0. Correct, since one of the values never appears for R beyond.

Hmm, but that's only true if the exhausted list is empty entirely? No: if P is exhausted (i == np_) then lastp = max(P) and remaining R > max(P) still contains v, so min would be min(lastp, lastq) which grows... Let me re-think. Both lists non-empty. The while loop runs while both i<np_ and j<nq_. Once one is exhausted, there are no more events from that list, but the other list still has events. Those events change lastq but min(lastp, lastq) — hmm, lastp is fixed, lastq increases. min could become lastp (fixed) when lastq ≥ lastp. So we do need to handle the remaining part.

Better approach: after the loop, handle the remaining events of the non-exhausted list: min = min(lastp, lastq). Since lastp (or lastq) fixed, and lastq increases, min(lastp, lastq) is non-decreasing until reaching lastp. So contributions differ.

Cleaner: restructure the loop: iterate over merged events with a sentinel. Use a merged list with a final "end" event at N+1? Let's just do:

Let me restructure: iterate over merged sequence of positions from P and Q with an appended sentinel: after the last event (the max of both maxes, call it M), from R = M to N, min(lastp, lastq) = min(maxP, maxQ) = lastp if... Actually at R=M, both lists fully processed: lastp = maxP (if P non-empty) and lastq = maxQ. So min = min(maxP, maxQ) constant for R in [M, N]. But wait — is it? For R > M, lastp and lastq unchanged, so yes min constant.

Hmm, but careful: min for R ≥ M is min(maxP, maxQ), and min for R in [M, N] all equal that. So:

Simplify algorithm:
- merged = sorted merge of P and Q (or use pointers).
- lastp = lastq = 0.
- prev_event = 0.
- For each event position e in merged: value m = min(lastp, lastq) after updating with event e; contribution = m * (next_event - e) where next_event is next event in merged, or N+1 for last... hmm.

Let's think: for R in [e_k, e_{k+1} - 1], the sets of occurrences of v and v+1 within [1,R] are the same as within [1,e_k]. So min is constant = m_k. So contribution = m_k * (e_{k+1} - e_k), with e_{m+1} = N+1 for the last event. That's the loop I wrote with the sentinel approach: just treat the end as N+1 and continue processing remaining events of the other list normally (they are events too).

So the fix: loop over all events (both lists), and after processing each event e with resulting m, contribution m * (next_event_pos - e) where next_event_pos is the next event position, or N+1 if no more events. Then when one list is exhausted, we still process the remaining events of the other list.

Let me restructure using merged lists:

```python
merged = sorted(P + Q)  # or merge with pointers
lastp = 0; lastq = 0
prev = 0
# iterate
idx = 0
L = len(merged)
for k in range(L):
    e = merged[k]
    if e in P_set... 
```

Simpler: use a set for P (positions of v) or use two pointers with merge. Let's do:

```python
i = j = 0
lastp = lastq = 0
prev = 0
while True:
    # find next event
    if i < np_ and (j >= nq_ or P[i] < Q[j]):
        e = P[i]; i += 1; lastp = e
    elif j < nq_:
        e = Q[j]; j += 1; lastq = e
    else:
        break
    m = lastp if lastp < lastq else lastq
    if m:
        # next event
        if i < np_ and (j >= nq_ or P[i] < Q[j]):
            nxt = P[i]
        elif j < nq_:
            nxt = Q[j]
        else:
            nxt = n + 1
        pair += m * (nxt - e)
```

That's fine, but a bit slow in Python for 3e5 total events; total events across all v is at most 2N = 6e5, so this loop runs ~6e5 iterations with moderate work. Should be OK in Python (maybe ~1-2 seconds). Let's optimize a bit.

Alternative approach for pair sum: For each v, count = sum over R of min(lastv(R), lastv1(R)). Another way: pair count = sum over pairs... Let's think of an alternative: for a subarray [L,R], it contains both v and v+1 iff L ≤ min(lastp, lastq). Alternative counting: sum over adjacent occurrences? Hmm.

Alternative: For each v, define the merged list of positions of v and v+1. Count subarrays containing both = number of (L,R) with L ≤ min(...). 

Another way: count = sum over occurrences... Let me think: The set of subarrays containing both = complement-ish. Alternatively: total pairs where both present = sum_{L} (R_max(L) - L + 1) where... For fixed L, [L,R] contains both iff R ≥ min(first occurrence of v ≥ L, first occurrence of v+1 ≥ L). So count = sum over L of (N - min(fv(L), fq(L)) + 1) when both exist. Hmm similar complexity.

I think the merged-event approach is fine. Let's also consider: total work is O(sum over v of (|P_v| + |P_{v+1}|)) which is at most 2N plus number of v with nonempty lists. Fine.

Actually there's a neater approach avoiding merged loops: For each v, count = sum over R of min(lastp(R), lastq(R)). Note that min(lastp, lastq) can be computed as: for each R, consider... Alternatively use the "contribution per pair of consecutive events" formulation.

Let me think about an entirely different way to compute pair sum that's vectorizable? Hmm, might be complex. Let's just write the loop carefully and optimize.

Total events ≤ 2N = 6e5. The inner loop with a few comparisons per iteration — maybe ~0.5-1.5s in CPython. Acceptable presumably.

But we could reduce work: only iterate over v where both pos[v] and pos[v+1] are non-empty; the number of such v is at most N/1 anyway but events total ≤ 2N.

Let me write it with a merged approach using precomputed lists:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    
    # distinct sum
    last = [0]*(n+2)
    total = 0
    for i in range(1, n+1):
        v = A[i-1]
        p = last[v]
        total += (i - p) * (n - i + 1)
        last[v] = i
    
    # positions
    pos = [[] for _ in range(n+2)]
    for i in range(1, n+1):
        pos[A[i-1]].append(i)
    
    pair = 0
    for v in range(1, n):
        P = pos[v]
        Q = pos[v+1]
        if not P or not Q:
            continue
        np_ = len(P); nq_ = len(Q)
        i = j = 0
        lastp = 0; lastq = 0
        while i < np_ and j < nq_:
            if P[i] < Q[j]:
                lastp = P[i]; i += 1
            else:
                lastq = Q[j]; j += 1
            m = lastp if lastp < lastq else lastq
            if m == 0:
                continue
            # next event
            if i < np_ and (j >= nq_ or P[i] < Q[j]):
                nxt = P[i]
            elif j < nq_:
                nxt = Q[j]
            else:
                nxt = n + 1
            pair += m * (nxt - (lastp if lastp < lastq else 0))  # hmm need current event position
```

Careful: the current event position is e = max(lastp, lastq) if lastp != lastq... Actually events are distinct positions (each position has one value). The current event position e = lastp if lastp > lastq else lastq (the one just updated). Since positions distinct, lastp != lastq unless one is 0. So e = lastp if lastp > lastq else lastq.

Hmm, let me restructure more clearly:

```python
        i = j = 0
        lastp = 0; lastq = 0
        prev_pos = 0
        while True:
            # determine next event
            if i < np_:
                if j < nq_ and Q[j] < P[i]:
                    e = Q[j]; j += 1; lastq = e
                else:
                    e = P[i]; i += 1; lastp = e
            elif j < nq_:
                e = Q[j]; j += 1; lastq = e
            else:
                # final segment
                m = lastp if lastp < lastq else lastq
                if m: pair += m * (n + 1 - prev_pos)
                break
            m = lastp if lastp < lastq else lastq
            if m:
                pair += m * (e - prev_pos)
            prev_pos = e
```

This handles: for R in [prev_pos+1, e], min is m (the value after processing event e)? Hmm, careful with indexing. Let me define: after processing all events with position ≤ x, define m(x) = min(lastp(x), lastq(x)). For R from e_prev+1 to e_current, m(x) = m(e_current)... no wait. For R in [e_prev + 1, e_next - 1] where e_prev is the previous event and e_next the next event, the occurrence set within [1,R] equals that within [1, e_prev]... Hmm, no: for R in [e_prev, e_next - 1], sets are the same as [1, e_prev]. So contribution = m(e_prev) * (e_next - e_prev).

Let me restructure with that: iterate events; maintain m_after = min after processing events up to current event. Then contribution = m_after_current * (next_event - current_event). And at the end, after the last event (position M), contribution = m_final * (N+1 - M).

Simplify: build merged event list M_1 < M_2 < ... < M_K, compute running mins. Then sum.

Let me write it as:

```python
        i = j = 0
        lastp = 0; lastq = 0
        prev = 0
        # iterate over all events
        cnt_events = np_ + nq_
        for _ in range(cnt_events):
            if i < np_ and (j >= nq_ or P[i] < Q[j]):
                e = P[i]; i += 1; lastp = e
            else:
                e = Q[j]; j += 1; lastq = e
            m = lastp if lastp < lastq else lastq
            # determine next event position
            if i < np_ and (j >= nq_ or P[i] < Q[j]):
                nxt = P[i]
            elif j < nq_:
                nxt = Q[j]
            else:
                nxt = n + 1
            if m:
                pair += m * (nxt - e)
            prev = e
```

This is correct. But the double checking is a bit expensive. Alternative simpler approach: append sentinel.

Actually, we can avoid computing nxt each time by noting nxt is the position of the next event, which we compute at the start of the next iteration. So restructure:

```python
        events = []  # could avoid building
```

Hmm. Alternatively:

```python
        i = j = 0
        lastp = 0; lastq = 0
        e = 0
        while i < np_ and j < nq_:
            if P[i] < Q[j]:
                lastp = P[i]; e = P[i]; i += 1
            else:
                lastq = Q[j]; e = Q[j]; j += 1
            ...
```

Let me think about a much simpler formulation. Note that min(lastp, lastq) for R... Let's define the merged sequence of positions where a change happens. Actually, here's a neat trick:

count(v) = number of subarrays [L,R] containing at least one v and at least one v+1.

= sum over R of min(lastv(R), lastv1(R)).

Alternatively, using "for each L": count = sum over L of (N + 1 - max(fv(L), fq(L)))... no, min of first occurrences: need R ≥ max(fv(L), fq(L)) → count = N - max(...) + 1.

Hmm, sum over L of (N + 1 - max(fv(L), fq(L))). Here fv(L) = first occurrence of v at index ≥ L, which is a step function decreasing as L increases: for L in (P_{k-1}, P_k], fv(L) = P_k. Similarly for fq. So max(fv(L), fq(L)) over L in a segment between consecutive "breakpoints" (union of P and Q breakpoints) is constant. Same structure.

Either way, similar loop. Let's just implement with care and maybe optimize with a merged loop that iterates over the union.

Alternative optimization: precompute merged arrays. For each v, we need P and Q. Note sum of len(P)+len(Q) over valid v ≤ 2N.

Let me write:

```python
    for v in range(1, n):
        P = pos[v]; Q = pos[v+1]
        if not P or not Q:
            continue
        # merged iteration
        i = 0; j = 0
        np_ = len(P); nq_ = len(Q)
        lp = 0; lq = 0
        cur = 0  # current R lower bound start
        # We'll process events
        # Build merged positions quickly using heapq.merge or manual
        ...
```

I think the cleanest: compute merged list via a simple loop and compute contributions. Let me write straightforwardly:

```python
        merged_positions = []
        # too costly to build lists? total size 2N so fine memory-wise, but building lists costs time.
```

Total 2N = 600k operations for building, that's fine.

Alternatively: since we need min(lastp, lastq) per R and then multiply by segment length, maybe use a different decomposition:

count(v) = sum_{R} min(lastp(R), lastq(R)).

Hmm, note min(lastp, lastq) = sum_{x=1}^{N} [x ≤ lastp and x ≤ lastq] = sum over x of [last occurrence of v ≤ ... ] hmm: x ≤ lastp(R) means there's an occurrence of v at position ≤ x... no: x ≤ lastp(R) ⟺ lastp(R) ≥ x ⟺ exists occurrence of v in [1, ...]. Hmm, lastp(R) ≥ x means there is an occurrence of v at position ≥ x and ≤ R. So x ≤ min(lastp, lastq) ⟺ ∃ occurrence of v in [x,R] and ∃ occurrence of v+1 in [x,R].

So count(v) = sum over R sum over x ≤ R, [∃v in [x,R], ∃(v+1) in [x,R]] — that's just counting triples, not simpler.

OK let's just write the two-pointer loop efficiently. Let me write it as tight as possible:

```python
    ans = total - pair
```

Let me write final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    A = list(map(int, A))
    
    # part 1: sum of distinct counts
    last = [0]*(n+2)
    total = 0
    for i in range(1, n+1):
        v = A[i-1]
        total += (i - last[v]) * (n - i + 1)
        last[v] = i
    
    # positions of each value
    pos = [[] for _ in range(n+2)]
    for i in range(1, n+1):
        pos[A[i-1]].append(i)
    
    pair = 0
    for v in range(1, n):
        P = pos[v]
        if not P:
            continue
        Q = pos[v+1]
        if not Q:
            continue
        np_ = len(P); nq_ = len(Q)
        i = 0; j = 0
        lp = 0; lq = 0
        while True:
            # advance to next event, computing contribution of segment before it
            if i < np_:
                if j < nq_:
                    pq = P[i]; qq = Q[j]
                    if pq < qq:
                        e = pq; i += 1; lp = e
                    else:
                        e = qq; j += 1; lq = e
                else:
                    e = P[i]; i += 1; lp = e
            else:
                if j < nq_:
                    e = Q[j]; j += 1; lq = e
                else:
                    break
            m = lp if lp < lq else lq
            if m:
                # segment [prev, e-1] had min value m_prev... 
```

I need to be careful about which value multiplies which segment length. Let's do it as: keep track of `prev_event` and `m_prev` (min after processing prev_event). At each new event e: contribution += m_prev * (e - prev_event); then update m_prev after processing e.

```python
        prev = 0
        mprev = 0
        i = j = 0
        lp = lq = 0
        while i < np_ or j < nq_:
            if i < np_ and (j >= nq_ or P[i] < Q[j]):
                e = P[i]; i += 1; lp = e
            else:
                e = Q[j]; j += 1; lq = e
            if mprev:
                pair += mprev * (e - prev)
            prev = e
            mprev = lp if lp < lq else lq
        # tail
        if mprev:
            pair += mprev * (n + 1 - prev)
```

This is correct: for R in [prev+1, e] (i.e., from just after previous event up to current event), the min value is mprev (which is min after processing prev). Number of such R is e - prev. Yes: R ranges from prev+1 to e inclusive → e - prev values. And for those R, the occurrence set within [1,R] = occurrence set within [1, prev] (no events in (prev, e)). ✓.

Initial: prev=0, mprev=0 → first segment contributes 0 ✓ (no occurrences before first event).

Tail: after all events, last event position = M = max(maxP, maxQ). For R in [M+1, N], min is mprev → mprev * (N+1 - (M+1)) = mprev*(N - M) = mprev*(n+1-prev-1)... wait prev = M, so tail = mprev * (n+1 - prev) would be mprev*(n+1-M) which counts R from M+1 to n → that's n - M values. Hmm: number of R in [M+1, N] is N - M. And (n+1-prev) = n+1-M ≠ n-M. Let me recount: R ranges over [prev+1, N] → count = N - prev = N - M. So tail contribution = mprev * (n - prev). Let me redo the segment counting too: R in [prev+1, e] → count = e - prev ✓ consistent.

So tail: pair += mprev * (n - prev) if prev < n. Since prev = max occurrence, could be n. Then n - prev = 0. Fine.

Great.

Let's verify with sample 1: A = 1 3 1 4. pos: 1:[1,3], 2:[], 3:[2], 4:[4].
v=1: P=[1,3], Q=pos[2]=[] → skip.
v=2: P=pos[2]=[] skip.
v=3: P=[2], Q=pos[4]=[4]. Events: e=2 (lp=2), mprev was 0 → 0 contribution, prev=2, mprev = min(2, 0) = 0. Next event e=4 (lq=4), mprev=0 → 0 contribution, prev=4, mprev = min(2,4)=2. Tail: pair += 2*(4-4) = 0. So pair = 0? But we computed pair_sum should be 2 for sample 1 (18 - 16 = 2).

Wait: subarrays containing both 3 and 4: (1,4) and (2,4). So 2 subarrays. My loop gives 0. Let's see where it fails.

Events: P=[2] (value 3), Q=[4] (value 4). Merged: e=2 → lp=2, lq=0 → min=0 → no occurrences of 4 yet, correct 0. e=4 → lq=4, lp=2 → min=2. Contribution for segment [prev+1, e] = [3,4] with mprev=0 → 0. Then tail: R in [5,4] → empty. So total 0. But the actual count: R=4: min(lastp, lastq) = min(2,4) = 2 → 2 subarrays ([1,4] and [2,4]). The tail should cover R ≥ ... hmm. R=4 is an event position; contribution of R=4 should use min after processing event at 4, which is 2. My formulation assigns segment [prev+1, e] to mprev = min after prev event — that's wrong! For R = e itself, the events at e are included.

Let me redo. For R in [prev, e-1]: occurrence set within [1,R] = within [1, prev] → min = mprev. So R ranges from prev to e-1, count = e - prev. With prev = 0 initially: R in [0, e-1] but R ≥ 1, so R ∈ [1, e-1], count e-1 but mprev=0 anyway.

Then after processing event e: for R ∈ [e, e'-1] where e' is next event: count = e' - e, min = m after e.

So: contribution = m_after(e) * (e' - e). Which is what I wrote in the first attempt (using nxt). Let's re-derive with the "prev" tracking: at event e, after updating, m = min(lp, lq); next event e' (or N+1 if none). Contribution = m * (e' - e). Equivalent: we can accumulate as: when we get event e', add m_prev * (e' - e_prev) — that's what I had... no wait. m_prev should be min after processing event e_prev (not before). In my code, `prev` and `mprev` are updated AFTER the contribution: 

```
if mprev: pair += mprev * (e - prev)
prev = e
mprev = min(lp,lq)
```

Here at the time of computing contribution, mprev = min after the previous event, and prev = previous event position, and we add mprev * (e - prev). But the correct formula is: min after prev event times (e - prev) where e is the next event. Hmm, that's exactly mprev*(e - prev) if prev is the position of the previous event and mprev is min after that event, and the segment is R ∈ [prev, e-1] with count e - prev. Yes! So actually my code IS correct... let me recheck the sample.

Sample 1, v=3: P=[2], Q=[4].
Iteration 1: e = 2 (P[0]=2 < Q[0]=4). i=1, lp=2. mprev initially 0, prev initially 0 → contribution 0 (skipped since mprev=0). prev=2. mprev = min(lp=2, lq=0) = 0.
Iteration 2: e = 4 (Q[0]=4; i=1=np_ so take Q). j=1, lq=4. mprev = 0 → contribution 0. prev=4. mprev = min(2,4)=2.
Loop ends (i=1=np_, j=1=nq_).
Tail: pair += mprev * (n - prev) = 2 * (4-4) = 0.

But the correct answer: R=4 → min=2 → contributes 2. Where does R=4 fall? In the tail: R ∈ [prev, N] = [4, 4]. So tail should be mprev * (N - prev + 1) = 2 * (4 - 4 + 1) = 2 ✓.

Let me recheck the segment logic: For event e_k, segment is R ∈ [e_k, e_{k+1} - 1] with min = m after e_k. So with prev = e_k and next event e_{k+1}: count = e_{k+1} - e_k ✓ (matches "mprev*(e - prev)" when e = next event and mprev = min after prev). And the final segment: R ∈ [e_K, N] → count = N - e_K + 1 ✓.

So fix tail: `pair += mprev * (n - prev + 1)`.

Let me re-verify sample 1: pair = 2 ✓ (matches earlier calculation of pair_sum = 2, and distinct sum 18 → 18-2 = 16 ✓).

Verify sample 2: A = [3,1,4,2,4], n=5. pos: 1:[2], 2:[4], 3:[1], 4:[3,5].
total = 32.
v=1: P=[2], Q=pos[2]=[4]. Events: e=2 (lp=2, mprev=0 → 0), prev=2, mprev=min(2,0)=0. e=4 (lq=4): mprev=0 → 0; prev=4; mprev=min(2,4)=2. Tail: 2*(5-4+1) = 2*2 = 4 ✓.
v=2: P=pos[2]=[4], Q=pos[3]=[1]. Events: e=1 (Q, lq=1), mprev=0, prev=1, mprev=min(0,1)=0. e=4 (P, lp=4): mprev 0 → 0; prev=4; mprev=min(4,1)=1. Tail: 1*(5-4+1)=2 ✓ (total 2).
v=3: P=[1], Q=pos[4]=[3,5]. Events: e=1 (lp=1), mprev=0→0, prev=1, mprev=min(1,0)=0. e=3 (Q): mprev=0→0; prev=3; mprev=min(1,3)=1. e=5 (Q): mprev=1 → pair += 1*(5-3) = 2; prev=5; mprev=min(1,5)=1. Tail: 1*(5-5+1)=1. Total for v=3: 3 ✓.
v=4: P=pos[4]=[3,5], Q=pos[5]=[] → skip.
pair total = 4+2+3 = 9 ✓. Answer 32-9 = 23 ✓.

Now check the total (distinct sum) formula: (i - last[v]) * (n - i + 1). For sample 2: computed 32 ✓.

Now performance. N = 3e5. Loops: main distinct loop (3e5 iterations), positions building loop (3e5), and the pair loop (~6e5 iterations total plus overhead per v up to N). Should be OK, maybe ~1s. Let's optimize a bit.

For distinct sum, we can compute more efficiently:
```python
last = {}  # or list
total = 0
for i, v in enumerate(A, 1):
    total += (i - last[v]) * (n - i + 1)
    last[v] = i
```
Using a list of size n+1. That's fine.

For positions: 
```python
pos = [[] for _ in range(n+2)]
for i, v in enumerate(A, 1):
    pos[v].append(i)
```
Fine.

Pair loop: iterate v in range(1, n) where pos[v] and pos[v+1] non-empty.

Alternative for pair computation, a possibly faster approach: for each v with both P and Q non-empty, we can compute using arrays. Let's think about a vectorized approach with numpy... Might be complicated but let's consider.

Actually here's a thought: pair_sum = sum over v of count(v). count(v) = number of (L,R) pairs where both v and v+1 in A[L..R].

Alternative: For each subarray... hmm.

Another approach: Let's compute for each index i, ... hmm.

Alternative formulation: count(v) = sum_{L=1}^{N} (N - max(fv(L), fq(L)) + 1)^+ where both exist. 

Alternative: Think of it as: for each pair (L,R), count adjacent-value pairs present. Equivalent to: pair_sum = sum over subarrays of #(descents... no, adjacencies).

Hmm, another approach: For each v, count(v) = number of (L,R) with both. Let's define for each position i, we could handle... I think the loop approach is fine. Let's estimate: 6e5 iterations of a while loop with ~6 comparisons and arithmetic each → maybe 0.6-1.0 s in CPython. Plus other loops. Probably acceptable (typical limits 2-5 s... though for Python on AtCoder usually the limit is like 2s but often extended; we can't know). Let's try to optimize.

Optimization idea: We can avoid the two-pointer merge by processing differently. Note:

count(v) = sum over R of min(lastp(R), lastq(R)).

Alternatively: count(v) = sum over subarrays containing both = (total subarrays) - (# missing v) - (# missing v+1) + (# missing both).

# missing v = sum over subarrays not containing v = sum over gaps: if positions of v are p_1..p_a, gaps: [1, p_1-1], [p_1+1, p_2-1], ..., [p_a+1, N]. Sum of len*(len+1)/2 over gaps. Similarly for v+1. # missing both = subarrays containing neither v nor v+1: positions where both values could be excluded — merge positions of v and v+1 into sorted list, gaps between them, sum len*(len+1)/2.

That's O(a + b) per v too but with simpler operations. Hmm, but still loops.

Actually here's a neat way: total subarrays missing both v and v+1 = sum over segments between consecutive "relevant" positions. That requires merged list anyway. Hmm.

Alternative: use numpy-based counting? Let's think.

Actually here's a different approach for the whole problem which might be more numpy-friendly... Let's think.

Total distinct sum: computable with numpy-ish? prev[i] computed via loop over A (needs a scan). Could use pandas or numpy tricks: for each value, positions; prev[i] = previous position of same value. Using np.maximum.accumulate with tricks... There's a trick: for array A, compute for each i, prev occurrence index. Can do: create array of -1 then for each value use np.where... Not straightforwardly vectorized without groupby.

Honestly, a plain Python loop of 3e5 iterations is fine (~0.1-0.2 s). The pair loop with 6e5 iterations is the main cost. Let's write it as efficiently as possible.

Idea to speed up: handle the merge using precomputed merged lists. For each v, P and Q. We could merge using a single loop:

```python
    for v in range(1, n):
        P = pos[v]; Q = pos[v+1]
        la = len(P); lb = len(Q)
        if la == 0 or lb == 0: continue
        lp = 0; lq = 0
        prev = 0; mprev = 0
        i = 0; j = 0
        while True:
            # choose smaller
            ...
```

Alternative trick: instead of merging with a while loop, note:

count(v) = sum_{R} min(lastp(R), lastq(R)).

We can write: min(a,b) = a + b - max(a,b) ... no. min(a,b) = sum_{x≥1} [a ≥ x][b ≥ x].

Hmm.

Alternative: Let's think about computing count(v) differently: 

count(v) = number of pairs (L,R) such that [L,R] contains both values. For a subarray to contain both, let's define for each L: need R ≥ g(L) = max(fv(L), fq(L)). So count(v) = sum over L with both existing of (N - g(L) + 1).

fv(L) is a non-increasing step function of L: for L in (p_{k-1}, p_k], fv(L) = p_k. Similarly fq. So g(L) = max of these. Over intervals between consecutive breakpoints of the merged set, g is constant. Same merged loop.

OK. Alternatively we can use numpy for this: For each L from 1 to N, we need max(fv(L), fq(L)). We could compute arrays fv and fq for all L using the "next occurrence" arrays: nxtv[i] = first occurrence of A[i]... no, we need per-value first occurrence ≥ L.

Hmm, here's a numpy approach: Let's define for each value v, an array F_v[L]. Too much memory for all v.

Alternatively, think globally: For each pair of adjacent values (v, v+1), we want count. Let's think of the problem as: for each L, and each value v, we need... no.

Let me just do the loop but optimize it. Another optimization: skip the merge loop by iterating over the merged positions computed via sorted(P+Q)? Building merged list per v: sorted(P+Q) is O((a+b) log(a+b)) but with C-level speed for small lists. Then we need to know which positions belong to P — use a set? That's slower.

Alternative approach without merge: 

count(v) = sum over R min(lastp(R), lastq(R)). 

Let's split: For R in the range where lastp ≥ lastq... Hmm.

Alternative decomposition: count(v) = sum_{x=1}^{N} #{R ≥ x : ∃ v in [x,R], ∃ (v+1) in [x,R]}? Let's check: number of (L,R) with L ≤ min(lastp(R), lastq(R)) = number of pairs (L,R) with L ≤ R and ∃v,∃v+1 in [L,R]. For fixed L, R must be ≥ max(fv(L), fq(L)). Hmm, this is counting pairs. Alternatively count pairs (x, R) with x ≤ R ... equals number of (L,R) pairs where we pick x = L. Circular.

Let me think about the "gaps" formula more concretely since it might allow vectorization:

count(v) = T - M_v - M_{v+1} + M_{both}, where T = N(N+1)/2, M_v = # subarrays avoiding v, M_{v+1} = # subarrays avoiding v+1, M_{both} = # subarrays avoiding both.

M_v = sum over maximal segments of positions not containing v of len*(len+1)/2. Segments determined by gaps around occurrences of v. This can be computed from P: boundaries 0, p_1, ..., p_a, N+1: segment lengths p_1 - 0 - 1, p_2 - p_1 - 1, ..., N - p_a. So M_v = sum of tri(k) for k in those lengths.

M_both = computed on merged positions of v and v+1. Requires merge.

Hmm, still need merges. But maybe there's a way: M_both(v) = # subarrays avoiding v and v+1 = sum over R of (number of L such that [L,R] avoids both) = sum over R of lastgap(R) where lastgap(R) = index of last position ≤ R that is v or v+1. 

Alternatively: define B[i] = "block id" for each position... For positions with value v or v+1, they break blocks. Hmm.

I think a single merged loop is unavoidable but let's just make it fast. Actually, here's another idea: use the structure differently.

Global idea: Let's compute for each pair (L,R)... no.

Alternative: Think of the answer as: for each R, and each v, ... hmm.

Let me think about computing the pair sum as follows: For each R from 1 to N, we maintain last[v] = last occurrence of v ≤ R. Then the number of adjacent pairs (v, v+1) both present ≤ R = sum over v of [last[v] > 0 and last[v+1] > 0]. Then pair_sum = sum over R of that. And when we process position R with value A[R] = u, we set last[u] = R, which affects the count only for pairs (u-1, u) and (u, u+1): the change is +1 for each of those pairs that becomes newly satisfied (wasn't satisfied before, now is). Because setting last[u] = R doesn't unsatisfy anything (it only makes things more present). So:

delta(R) = [last[u-1] > 0 before update] + [last[u+1] > 0 before update] where these indicate whether u-1 and u+1 already appeared in A[1..R-1].

Wait: count(R) = count(R-1) + changes. A pair (v,v+1) transitions from not-both-present to both-present at R if A[R] ∈ {v, v+1} and the other one appeared before. So:

pair_sum = sum over R of count(R) where count(R) = number of v such that both v and v+1 appear in A[1..R].

count(R) = count(R-1) + [A[R] > 1 and appeared(A[R]-1) in prefix] + [A[R] < N and appeared(A[R]+1) in prefix].

So we just need a boolean array seen[] of size N+2, and iterate R from 1 to N:

```python
seen = bytearray(n+2)
cnt = 0
pair = 0
for i in range(1, n+1):
    u = A[i-1]
    add = 0
    if u > 1 and seen[u-1]: add += 1
    if u < n and seen[u+1]: add += 1
    seen[u] = 1
    cnt += add
    pair += cnt
```

That's a single loop of N iterations with simple operations — much faster than the merged approach! Let's verify with sample 2: A = [3,1,4,2,4].
i=1,u=3: seen[2]=0, seen[4]=0 → add 0. cnt=0, pair=0. seen[3]=1.
i=2,u=1: u>1? no (u=1). u<n=5 and seen[2]=0 → add 0. cnt=0. seen[1]=1.
i=3,u=4: seen[3]=1 → +1; seen[5]=0 → +0. add=1. cnt=1, pair=1. seen[4]=1.
i=4,u=2: seen[1]=1 → +1; seen[3]=1 → +1. add=2, cnt=3, pair=4. seen[2]=1.
i=5,u=4: seen[3]=1 → +1; seen[5]=0. add=1, cnt=4, pair=8. seen[4] already 1.

Hmm, but careful: at i=5, u=4 already seen; the pair (3,4) was already counted at i=3 (cnt went from 0 to 1). The pair (4,5) not counted. But at i=5 we add +1 for seen[3] — but pair (3,4) was already both present! That's a bug: we'd double count.

We need: add only if the pair wasn't already satisfied. So track properly: when processing u, the pair (u-1,u) becomes satisfied if u-1 seen before AND u not seen before... Hmm, but if u was seen before then pair (u-1,u) would already be satisfied if u-1 was seen then... Actually if u seen before and u-1 not seen before, then pair (u-1,u) becomes satisfied now. If u seen before and u-1 seen before, pair already satisfied (when the later of them appeared). If u not seen before and u-1 seen: pair becomes satisfied now. If neither seen: no.

So the condition: pair (u-1,u) newly satisfied at step i iff (exactly one of u, u-1 seen in prefix, or... ) Let's define s1 = seen[u-1] before update, s2 = seen[u] before update. Pair (u-1,u) newly satisfied iff (s1 and not s2) or (s2 and not s1) or (not s1 and not s2)?? No: if neither seen before, then after setting seen[u]=1, still only u present → not both. So newly satisfied iff exactly one of s1, s2 is true... but careful with s2: after this update, u is present. If s2 false and s1 true → both present now → newly satisfied ✓. If s2 true and s1 false → both present now ✓. If both true → was already satisfied ✓ (no add). If both false → only u present → no.

So condition = s1 XOR s2.

But wait, can both be true and pair not satisfied? No: if both u-1 and u present in prefix, the pair is satisfied.

So:
```python
for i in range(1, n+1):
    u = A[i-1]
    add = 0
    if u > 1 and seen[u-1] != seen[u]: add += 1
    if u < n and seen[u+1] != seen[u]: add += 1
    seen[u] = 1
    cnt += add
    pair += cnt
```
Hmm, but need to be careful with seen[u] read before setting it to 1 — yes, compute both before setting seen[u]=1.

Let me re-verify sample 2: A = [3,1,4,2,4], n=5.
i=1, u=3: seen[2]=0, seen[3]=0 → equal → no add. seen[4]=0 vs seen[3]=0 → equal → no add. seen[3]=1. cnt=0. pair=0.
i=2, u=1: u>1? no. u=1<5: seen[2]=0, seen[1]=0 → equal → no. seen[1]=1. cnt=0, pair=0.
i=3, u=4: u>1: seen[3]=1, seen[4]=0 → differ → add 1. u=4<5: seen[5]=0, seen[4]=0 → equal → no. seen[4]=1. cnt=1. pair=1.
i=4, u=2: seen[1]=1 vs seen[2]=0 → differ → add. seen[3]=1 vs seen[2]=0 → differ → add. add=2. seen[2]=1. cnt=3. pair=1+3=4.
i=5, u=4: seen[3]=1 vs seen[4]=1 → equal → no. seen[5]=0 vs seen[4]=1 → differ → add 1. seen[4]=1 (already). cnt=4. pair=4+4=8.

pair = 8. But expected pair_sum = 9. Hmm. Let's recheck: pairs satisfied at each R:
R=1: {3} → 0 adjacent pairs.
R=2: {3,1} → 0.
R=3: {3,1,4} → (3,4) → 1.
R=4: {1,2,3,4} → (1,2),(2,3),(3,4) → 3.
R=5: {1,2,3,4} → 3.
Sum over R: 0+0+1+3+3 = 7. Hmm, but pair_sum should be sum over all subarrays (L,R) of #(adjacent pairs present) = sum over R of sum over L. Let's compute: sum over subarrays.

Let's list subarrays and adjacent-pair counts:
(1,1){3}:0; (1,2){1,3}:0; (1,3){1,3,4}:1; (1,4){1,2,3,4}:3; (1,5):3
(2,2){1}:0; (2,3){1,4}:0; (2,4){1,2,4}:1; (2,5){1,2,4}:1
(3,3){4}:0; (3,4){2,4}:0; (3,5){2,4}:0
(4,4){2}:0; (4,5){2,4}:0
(5,5){4}:0
Sum = (0+0+1+3+3) + (0+0+1+1) + (0+0+0) + (0+0) + 0 = 7+2 = 9 ✓.

And my per-R incremental: sum over R of count(R) counts, for each R, all L: count(R) = # adjacent pairs present in A[1..R]. But we need for each subarray (L,R), the count of adjacent pairs in A[L..R]. That's different! The pair sum is sum over (L,R) of f-adjacency, not sum over R of prefix counts. Oops.

Right — the pair sum term is: sum over (L,R) of #adjacent pairs (v,v+1) both present in A[L..R]. That equals sum over v of #{(L,R) : both v,v+1 in [L,R]} which is what I computed with merged loop (9 ✓ for sample 2). The incremental prefix approach computes sum over R of #adjacent pairs in prefix [1..R], which is different.

Hmm, but maybe there's an analogous incremental approach: For fixed L, as R increases, count_L(R) = # adjacent pairs in A[L..R], and the sum over R of that... Same problem symmetric.

Alternative: For fixed R, as L decreases... The sum over all (L,R) of adjacency count. Let's think: for each adjacent value pair v (both v and v+1 present somewhere), the number of subarrays containing both = sum over occurrences... Let's compute using: for positions p of v and q of v+1: number of subarrays containing both = sum over pairs... Standard: Let's sort all occurrences of v and v+1 by position. For each occurrence at position x of value v+1 (say), the subarrays containing this occurrence of v+1 and some earlier occurrence of v and some... Hmm, the standard technique: count subarrays containing at least one occurrence of each = sum over each occurrence, using "last occurrence of the other value before/after".

For each position i with A[i] = v: count subarrays where i is the first occurrence of v+1 in [L,R]... Hmm, let's use: each valid subarray [L,R] has a unique pair (i,j)? Not unique unless we take specific ones. Standard approach: For each subarray containing both values, consider the last occurrence of v+1... hmm.

Alternative: Use the min(lastp, lastq) approach as before, but compute it efficiently. Let's think about: for each R, count = min(lastp(R), lastq(R)). Sum over R and v.

Hmm, alternative approach: For each v, count(v) = sum over pairs (occurrence i of v, occurrence j of v+1) ... no.

Let's think again about the structure: Let me define for each position k, and each pair of adjacent values... 

Different idea: total pair_sum = sum over (L,R) of #adjacent pairs in A[L..R]. Equivalently, sum over v of #{(L,R) : both v and v+1 present}. 

Let's define for each L: F(L) = sum over R ≥ L of #adjacent pairs in A[L..R] = sum over v of (number of R such that both present in [L,R]) = sum over v of (N - g_v(L) + 1) where g_v(L) = max(fv(L), fv+1(L)).

Alternatively define for each R: G(R) = sum over L ≤ R of #adjacent pairs in A[L..R] = sum over v of (min(lastp(R), lastq(R))).

So pair_sum = sum over R of sum over v of min(lastp(R), lastq(R)).

Now, incremental over R: when we add position R with value u, last[u] becomes R. This affects only v = u-1 and v = u (the min values for those). Specifically:
- For v = u-1 (pair (u-1, u)): min(last[u-1], last[u]) — last[u] just became R (max), so min = last[u-1] (previous last occurrence of u-1, if any). The change in min = last[u-1] - previous min.
- For v = u: min(last[u], last[u+1]) — last[u] = R which is ≥ last[u+1], so min = last[u+1] (if exists) → min becomes min(R, last[u+1]) = last[u+1]. Change = last[u+1] - previous min.

So we can maintain an array S[v] = min(last[v], last[v+1]) and a running total T = sum_v S[v]. Then at each step, update S[u-1] and S[u] and T accordingly. Then pair_sum = sum over R of T_after_update.

Let's formalize: maintain last[v] for all v (0 if none). Define S[v] = min(last[v], last[v+1]) for v in 1..n-1. T = sum S[v]. At step R, u = A[R]: set last[u] = R. This changes S[u-1] = min(last[u-1], last[u]) and S[u] = min(last[u], last[u+1]). Since last[u] = R is the largest, S[u-1] becomes last[u-1] (old value) and S[u] becomes last[u+1] (old value). So:

newT = T - oldS[u-1] - oldS[u] + last[u-1] + last[u+1] (using old last values, before updating last[u]).

Then update last[u] = R, T = newT, pair += T.

Wait but S[u-1] and S[u] old values: S[u-1] = min(last[u-1], last[u])_old and S[u] = min(last[u], last[u+1])_old. After setting last[u] = R (the current maximum), new S[u-1] = min(last[u-1], R) = last[u-1] (old), new S[u] = min(R, last[u+1]) = last[u+1] (old). Yes.

Great, this is O(1) per position with a single loop! Total N iterations. 

Let's verify with sample 2: A = [3,1,4,2,4], n=5. last[] all 0 initially, S all 0, T=0.
R=1, u=3: oldS[2] = min(last[2],last[3]) = 0; oldS[3] = min(last[3],last[4]) = 0. newT = 0 - 0 - 0 + last[2] + last[4] = 0. last[3]=1. T=0. pair += 0 → 0.
R=2, u=1: oldS[0] — careful, v ranges 1..n-1; u-1 = 0 is invalid, skip. oldS[1] = min(last[1], last[2]) = 0. newT = T - 0 + last[1] + last[2] = 0. last[1] = 2. T = 0. pair += 0.
R=3, u=4: oldS[3] = min(last[3], last[4]) = min(1, 0) = 1. oldS[4] = min(last[4], last[5]) = min(0,0) = 0. newT = 0 - 1 - 0 + last[3] + last[5] = -1 + 1 + 0 = 0. last[4] = 3. T = 0. pair += 0.

Hmm but expected: after R=3, the set {3,1,4} has adjacent pair (3,4) → S[3] = min(last[3], last[4]) = min(1, 3) = 1. But my formula gives new S[3] = last[3] = 1. Let's recheck: newT = T - oldS[u-1] - oldS[u] + last[u-1] + last[u+1]. With u=4: oldS[3] = min(last[3], last[4]) = min(1,0) = 1, oldS[4] = min(last[4], last[5]) = 0. T was 0. newT = 0 - 1 - 0 + last[3] + last[5] = -1 + 1 + 0 = 0. But S[3] new should be min(last[3], last[4]=3) = 1, and S[4] new = min(3, last[5]=0) = 0. So new T should be 1, but formula gave 0. The issue: last[u-1] = last[3] = 1 — and I subtracted oldS[3] = min(last[3], last[4]) = 1 which was computed with old last[4] = 0. Formula: newS[u-1] = last[u-1]_old = 1 ✓, newS[u] = last[u+1]_old = last[5] = 0 ✓. New T = T - oldS[3] - oldS[4] + 1 + 0 = 0 - 1 - 0 + 1 + 0 = 0. But actual: T_old = sum over all v of S[v] where S[3] = 1 (pair (3,4): last[3]=1, last[4]=0 → min=0!). Wait: S[3] = min(last[3], last[4]) = min(1, 0) = 1? No! min(1, 0) = 0. I made an arithmetic error: min(1,0) = 0, not 1.

Redo: R=3, u=4: oldS[3] = min(last[3]=1, last[4]=0) = 0. oldS[4] = min(0,0) = 0. newT = 0 - 0 - 0 + last[3] + last[5] = 1 + 0 = 1. last[4] = 3. T = 1. pair += 1 → 1.

Check: after R=3, present = {1,3,4}; adjacent pairs present: (3,4) → S[3] = min(1,3) = 1 ✓ T=1 ✓.

Continue: R=4, u=2: oldS[1] = min(last[1]=2, last[2]=0) = 0. oldS[2] = min(last[2]=0, last[3]=1) = 0. newT = 1 - 0 - 0 + last[1] + last[3] = 1 + 2 + 1 = 4. last[2] = 4. T = 4. pair += 4 → 5.
Check: present {1,2,3,4}: adjacent pairs (1,2): min(2,4)=2; (2,3): min(4,1)=1; (3,4): min(1,3)=1 → total 4 ✓.

R=5, u=4: oldS[3] = min(last[3]=1, last[4]=3) = 1. oldS[4] = min(last[4]=3, last[5]=0) = 0. newT = 4 - 1 - 0 + last[3] + last[5] = 4 - 1 + 1 + 0 = 4. last[4] = 5. T = 4. pair += 4 → 9 ✓.

pair_sum = 9 ✓ and distinct sum = 32 → answer 23 ✓.

Let's also verify sample 1: A = [1,3,1,4], n=4. T=0, last all 0.
R=1,u=1: u-1=0 skip; oldS[1] = min(last[1], last[2]) = 0. newT = 0 - 0 + last[1](0) + last[2](0) = 0. last[1]=1. T=0. pair+=0.
R=2,u=3: oldS[2] = min(last[2]=0,last[3]=0)=0; oldS[3]=min(last[3]=0,last[4]=0)=0. newT = 0 - 0 - 0 + last[2](0) + last[4](0) = 0. last[3]=2. T=0. pair+=0.
R=3,u=1: skip u-1; oldS[1] = min(last[1]=1, last[2]=0) = 0. newT = 0 - 0 + last[1](1) + last[2](0) = 1. last[1]=3. T=1. pair += 1 → 1.
Check: present {1,3}: adjacent pairs: none (1&2: last[2]=0 → 0; 2&3: 0; 3&4: last[3]=2, last[4]=0 → 0). Hmm, T should be 0! But formula gives 1. 

Wait: newS[1] = min(last[1], last[2]) = min(3, 0) = 0. My formula said newS[u-1] = last[u-1]_old, i.e., newS[1]... hold on. u=1 here, so u-1=0 (skip) and u=1: newS[u] = newS[1] = min(last[1], last[2]) — since last[1] = R = 3 is the max, newS[1] = last[2] = 0 ✓. The formula: newT = T - oldS[u-1] - oldS[u] + last[u-1] + last[u+1] — but when u-1 = 0, we shouldn't subtract oldS[0] nor add last[0]. Hmm, but also newS[u-1] would be out of range. Let me re-derive: newT = T - oldS[u] (only the changed S[u] when u-1 out of range) + last[u+1]. So:

R=3, u=1: T = 0, oldS[1] = min(last[1]=1, last[2]=0) = 0. newT = 0 - 0 + last[2](0) = 0. last[1] = 3. T=0. pair += 0 → 0.

Check: T=0 ✓.

R=4, u=4: oldS[3] = min(last[3]=2, last[4]=0) = 0; oldS[4] = min(last[4]=0, last[5]=0) = 0 (u+1 = 5 > n, treat as no such value → newS[u] doesn't exist; skip). So newT = 0 - oldS[3] + last[3] = 0 - 0 + 2 = 2. last[4] = 4. T=2. pair += 2 → 2 ✓ (pair_sum = 2 as computed).

Great: pair_sum = 2, distinct = 18 → 16 ✓.

So the algorithm: maintain T = sum over v=1..n-1 of min(last[v], last[v+1]), with careful index bounds.

Implementation:
```python
last = [0]*(n+2)   # last[v] for v in 1..n; last[n+1] = 0 always
S = [0]*(n+1)      # S[v] for v in 1..n-1 (index up to n)
T = 0
pair = 0
for i in range(1, n+1):
    u = A[i-1]
    # compute newT
    lu = last[u]
    lm = last[u-1] if u > 1 else 0   # careful: u-1 >= 1 required
    lp = last[u+1] if u < n else 0   # u+1 <= n required
    # old S values
    old_s1 = S[u-1] if u > 1 else 0
    old_s2 = S[u] if u < n else 0
    newT = T - old_s1 - old_s2 + lm + lp
    # update
    if u > 1:
        S[u-1] = lm   # min(last[u-1], last[u]=i) = last[u-1] since i is max
    if u < n:
        S[u] = lp     # min(last[u], last[u+1]) = last[u+1]
    last[u] = i
    T = newT
    pair += T
```

Hmm wait, careful about the case where old_s1 and old_s2 overlap: S[u-1] and S[u] are distinct entries when both exist (u-1 ≠ u). Fine. But note S[u-1] = min(last[u-1], last[u]) and S[u] = min(last[u], last[u+1]). Both depend on last[u]. New: S[u-1] = min(last[u-1], i) = last[u-1] (since i > last[u-1]... unless last[u-1] = 0, then min(0, i) = 0 = last[u-1] ✓). S[u] = min(i, last[u+1]) = last[u+1] ✓ (0 if none).

So newT = T - old_s1 - old_s2 + (lm if u>1 else 0) + (lp if u<n else 0). But careful: if u == 1, S[u-1] = S[0] doesn't exist, so we don't subtract; and if u == n, S[u] = S[n] doesn't exist. Also we set S[u-1] = lm only if u-1 ≥ 1, and S[u] = lp only if u ≤ n-1.

Actually simpler: allocate S of size n+2 and define S[v] for v in 0..n where S[0] and S[n] are always 0 (never used). Then the code becomes:

```python
newT = T - S[u-1] - S[u] + last[u-1] + last[u+1]
S[u-1] = last[u-1]
S[u] = last[u+1]
last[u] = i
T = newT
pair += T
```
with last array indices 0..n+1 and last[0] = 0, last[n+1] = 0, and S[0] = 0, S[n] = 0 always (we set S[n] = last[n+1] = 0 ✓ and S[0] = last[0] = 0 ✓). So it works uniformly! Since last[u-1] when u=1 gives last[0] = 0, and S[0] = 0, so subtract 0 add 0 ✓. Similarly u=n: last[n+1] = 0, S[n] set to 0 ✓ (S[n] was always 0).

Wait, but is S[n] correct as "min(last[n], last[n+1])"? We define S only for v in 1..n-1 meaningfully; S[0] and S[n] are dummy zeros maintained consistently. Setting S[u-1] = last[u-1] when u=1 → S[0] = last[0] = 0 ✓ consistent. Setting S[u] = last[u+1] when u = n → S[n] = last[n+1] = 0 ✓.

Nice and clean.

Now the total loop:
```python
for i in range(1, n+1):
    u = A[i-1]
    pair += (T := T - S[u-1] - S[u] + last[u-1] + last[u+1])
    S[u-1] = last[u-1]
    S[u] = last[u+1]
    last[u] = i
```

Hmm, but we can combine with the distinct sum computation in the same loop! Let's do that.

Actually, the distinct sum can also be computed in this loop: total += (i - last[u]) * (n - i + 1); last[u] = i. Combined:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    last = [0]*(n+2)
    S = [0]*(n+2)
    T = 0
    total = 0
    pair = 0
    i = 0
    for u in A:
        i += 1
        total += (i - last[u]) * (n - i + 1)
        pair += T
        # update T
        T += last[u-1] + last[u+1] - S[u-1] - S[u]
        S[u-1] = last[u-1]
        S[u] = last[u+1]
        last[u] = i
    print(total - pair)
main()
```

Wait, order: T update happens after adding pair (which uses T before update) ✓. And `last[u-1]`, `last[u+1]`, `S[u-1]`, `S[u]` read before last[u] updated ✓ (note S[u] uses last[u+1], S[u-1] uses last[u-1]; both unaffected by last[u] update; but careful: if u-1 == u? No). Also note: when u = 1, S[0] and last[0] are index 0 which are in the arrays (size n+2, indices 0..n+1) ✓.

Careful about i and n-i+1 in the distinct formula: total += (i - last[u]) * (n - i + 1). Let's double check with sample 2: 
i=1,u=3: last[3]=0 → (1)*(5) = 5; total=5. last[3]=1.
i=2,u=1: (2)*(4)=8 → total=13. last[1]=2.
i=3,u=4: last[4]=0 → 3*3=9 → total=22. last[4]=3.
i=4,u=2: last[2]=0 → 4*2=8 → total=30. last[2]=4.
i=5,u=4: last[4]=3 → (5-3)*1=2 → total=32 ✓.

pair computed = 9 ✓. Answer 23 ✓.

Let me double-check the T-update once more with the sample 1 trace using this code:
n=4, A=[1,3,1,4]. last=[0]*6, S=[0]*6, T=0.
i=1,u=1: total += (1-0)*(4-1+1)=4. pair += 0. T += last[0]+last[2]-S[0]-S[1] = 0. S[0]=last[0]=0; S[1]=last[2]=0; last[1]=1. T=0.
i=2,u=3: total += (2-0)*(3) = 6 → 10. pair+=0. T += last[2]+last[4]-S[2]-S[3] = 0. S[2]=last[2]=0; S[3]=last[4]=0; last[3]=2. T=0.
i=3,u=1: total += (3-1)*(2) = 4 → 14. pair += 0. T += last[0]+last[2]-S[0]-S[1] = 0+0-0-0 = 0. S[0]=0; S[1]=last[2]=0; last[1]=3. T=0.
i=4,u=4: total += (4-0)*(1) = 4 → 18 ✓. pair += 0. T += last[3]+last[5]-S[3]-S[4] = 2+0-0-0 = 2. S[3]=last[3]=2; S[4]=last[5]=0; last[4]=4. T=2.
pair = 0+0+0+0 = 0? But expected pair=2. Hmm!

Wait: pair += T happens before the T update at each step. Let's re-trace:
i=1: pair += T(=0) → pair=0. Then T becomes 0.
i=2: pair += 0 → 0. T becomes 0.
i=3: pair += T = 0 → 0. T += last[0]+last[2]-S[0]-S[1] = 0 → T=0.
i=4: pair += T = 0 → 0. Then T = 0 + 2 = 2.
So pair = 0. But we determined pair_sum should be 2 (subarrays (1,4),(2,4) contain both 3 and 4).

Hmm, what's T supposed to represent? T = sum over v of min(last[v], last[v+1]) = number of (L,R) pairs ending at R... Let's see: after processing R, T = sum_v min(last[v](R), last[v+1](R)) = number of subarrays [L,R] containing both v and v+1 for each v, summed over v = G(R). Then pair_sum = sum over R of G(R). So we need pair += T where T is the value AFTER processing position R. So the order should be: update last and T first, then pair += T.

In my earlier manual trace: R=4 (u=4): newT = 2, pair += 2. And R=3: T after = 0, pair += 0. R=1: T=0, R=2: T=0. So pair = 0+0+0+2 = 2 ✓.

So order: update T first, then pair += T. Let's re-verify sample 2 with correct ordering:
A=[3,1,4,2,4].
R=1,u=3: T += last[2]+last[4]-S[2]-S[3] = 0 → T=0. pair += 0.
R=2,u=1: T += last[0]+last[2]-S[0]-S[1] = 0 → T=0. pair += 0.
R=3,u=4: T += last[3]+last[5]-S[3]-S[4] = 1+0-0-0 = 1 → T=1. pair += 1 → 1.
R=4,u=2: T += last[1]+last[3]-S[1]-S[2] = 2+1-0-0 = 3 → T=4. pair += 4 → 5.
R=5,u=4: T += last[3]+last[5]-S[3]-S[4] = 1+0-1-0 = 0 → T=4. pair += 4 → 9 ✓.

Great.

So code:

```python
for i, u in enumerate(A, 1):
    total += (i - last[u]) * (n - i + 1)
    T += last[u-1] + last[u+1] - S[u-1] - S[u]
    S[u-1] = last[u-1]
    S[u] = last[u+1]
    last[u] = i
    pair += T
print(total - pair)
```

Wait — careful with total: (i - last[u]) uses last[u] before update ✓, and last[u+1]/last[u-1] unaffected. But note: S[u-1] = last[u-1] must be assigned before last[u] changes? S[u-1] = min(last[u-1], last[u]); we set it to last[u-1] which is independent. ✓. Also note when u = n... S[u] = S[n] = last[n+1] = 0 ✓. And index n+1 exists in arrays of size n+2 ✓.

Edge case: n=1: A=[1]. Arrays size 3: indices 0,1,2. u=1: total += (1-0)*(1-1+1) = 1. T += last[0]+last[2]-S[0]-S[1] = 0. S[0]=0, S[1]=last[2]=0. last[1]=1. pair += 0. Output 1 ✓.

Let me verify sample 3 to be safe: N=10, A = 5 1 10 9 2 5 6 9 1 6, expected 129.

Let's compute distinct sum: positions 1..10 with values [5,1,10,9,2,5,6,9,1,6].
i=1,u=5: last[5]=0 → (1-0)*(10-1+1)=1*10=10. total=10. last[5]=1.
i=2,u=1: last[1]=0 → 2*9=18 → total=28. last[1]=2.
i=3,u=10: last=0 → 3*8=24 → total=52. last[10]=3.
i=4,u=9: last=0 → 4*7=28 → total=80. last[9]=4.
i=5,u=2: last=0 → 5*6=30 → total=110. last[2]=5.
i=6,u=5: last[5]=1 → (6-1)*(10-6+1)=5*5=25 → total=135. last[5]=6.
i=7,u=6: last=0 → 7*4=28 → total=163. last[6]=7.
i=8,u=9: last[9]=4 → (8-4)*(10-8+1)=4*3=12 → total=175. last[9]=8.
i=9,u=1: last[1]=2 → (9-2)*(10-9+1)=7*2=14 → total=189. last[1]=9.
i=10,u=6: last[6]=7 → (10-7)*1=3 → total=192. last[6]=10.
total = 192.

Expected answer 129 → pair should be 63.

Now compute T step by step. last all 0, S all 0 initially.

i=1,u=5: T += last[4]+last[6]-S[4]-S[5] = 0 → T=0. S[4]=last[4]=0; S[5]=last[6]=0; last[5]=1. pair += 0.
i=2,u=1: T += last[0]+last[2]-S[0]-S[1] = 0 → T=0. S[0]=0; S[1]=last[2]=0; last[1]=2. pair += 0 → 0.
i=3,u=10: T += last[9]+last[11]-S[9]-S[10] = 0+0-0-0=0 → T=0. S[9]=last[9]=0; S[10]=last[11]=0; last[10]=3. pair += 0.
i=4,u=9: T += last[8]+last[10]-S[8]-S[9] = 0+3-0-0 = 3 → T=3. S[8]=last[8]=0; S[9]=last[10]=3; last[9]=4. pair += 3 → 3.
i=5,u=2: T += last[1]+last[3]-S[1]-S[2] = 2+0-0-0 = 2 → T=5. S[1]=last[1]=2; S[2]=last[3]=0; last[2]=5. pair += 5 → 8.
i=6,u=5: T += last[4]+last[6]-S[4]-S[5] = 0+0-0-0 = 0 → T=5. S[4]=last[4]=0; S[5]=last[6]=0; last[5]=6. pair += 5 → 13.
i=7,u=6: T += last[5]+last[7]-S[5]-S[6] = 6+0-0-0 = 6 → T=11. S[5]=last[5]=6; S[6]=last[7]=0; last[6]=7. pair += 11 → 24.
i=8,u=9: T += last[8]+last[10]-S[8]-S[9] = 0+3-0-3 = 0 → T=11. S[8]=0; S[9]=last[10]=3; last[9]=8. pair += 11 → 35.
i=9,u=1: T += last[0]+last[2]-S[0]-S[1] = 0+5-0-2 = 3 → T=14. S[0]=0; S[1]=last[2]=5; last[1]=9. pair += 14 → 49.
i=10,u=6: T += last[5]+last[7]-S[5]-S[6] = 6+0-6-0 = 0 → T=14. S[5]=6; S[6]=last[7]=0; last[6]=10. pair += 14 → 63 ✓.

Answer = 192 - 63 = 129 ✓. 

Now let's write the final code, optimizing the loop. Using a single loop over A with enumerate.

Performance: 3e5 iterations with ~10 list operations each. Should be ~0.3-0.5 s. Fine.

Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    last = [0] * (n + 3)
    S = [0] * (n + 3)
    T = 0
    total = 0
    pair = 0
    i = 0
    for a in A:
        u = int(a)
        i += 1
        total += (i - last[u]) * (n - i + 1)
        lu1 = last[u-1]
        lup = last[u+1]
        T += lu1 + lup - S[u-1] - S[u]
        S[u-1] = lu1
        S[u] = lup
        last[u] = i
        pair += T
    sys.stdout.write(str(total - pair) + "\n")

main()
```

Careful: `last[u-1]` when u=1 → index 0 ✓ (last[0] = 0, and we never set last[0]). `last[u+1]` when u=n → index n+1 ✓ (within size n+3).

One concern: when u = n, S[u] = S[n] = last[n+1] = 0 ✓.

But wait: is there an issue where u-1 = u? No.

Another subtle issue: S[u-1] and S[u] — when we set S[u-1] = last[u-1] and S[u] = last[u+1], if u-1 == u (impossible) fine.

Hmm, but there's a subtle issue: when u-1 and u... e.g., u=1: we set S[0] = last[0] = 0 and S[1] = last[2]. S[0] is a dummy that should remain 0 ✓.

Also consider: after processing, is T always equal to sum_v min(last[v], last[v+1])? Let's double check the invariant maintenance: T = sum_{v=1}^{n-1} S[v] where S[v] = min(last[v], last[v+1]). When last[u] changes to i: only S[u-1] and S[u] change. If u-1 = 0, S[0] is dummy not in the sum, and its value 0 → contributes 0 to T ✓ (we treat it as part of T but it's always 0 and consistent). Similarly S[n] dummy always 0.

Actually hold on: is S[0] always 0? S[0] = last[u-1] when u = 1 → last[0] = 0 always ✓ (we never modify last[0]). S[n] = last[n+1] = 0 always ✓.

Good.

Now let's also double check that f(L,R) = distinct - adjacency count, using the block argument. Yes, argued above.

Also need to double-check the operation definition: "Choose integers l, r with l ≤ r such that every integer from l through r appears at least once on the blackboard." — yes, all of l..r must be present. "Then, erase all integers from l through r that are on the blackboard." Yes.

Hmm, but one subtlety: could an operation erase values in a way that reduces the count below the block count? E.g., consider set {1,2,3} where... no, minimum is #blocks as argued (each op's interval ⊆ one block since all values in [l,r] must be present, hence contiguous within the set; the interval [l,r] consists of present values, all of l..r present → [l,r] ⊆ set of present values → so [l,r] lies within a maximal run of the current set, which is contained in a maximal block of the original set). Each block has at least one value that must be erased by some op, and that op's interval lies in one block; so #ops ≥ #blocks. ✓

Final code. Also handle possible case where input might have fewer tokens... not needed.

Let me also consider reading efficiency: data = sys.stdin.buffer.read().split() gives bytes; converting with int() in the loop. Alternatively map all at once: A = list(map(int, data[1:1+n])). That's faster (C-level map). Memory: 3e5 ints fine.

Final:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    last = [0] * (n + 3)
    S = [0] * (n + 3)
    T = 0
    total = 0
    pair = 0
    i = 0
    for u in A:
        i += 1
        total += (i - last[u]) * (n - i + 1)
        lu1 = last[u-1]
        lup = last[u+1]
        T += lu1 + lup - S[u-1] - S[u]
        S[u-1] = lu1
        S[u] = lup
        last[u] = i
        pair += T
    print(total - pair)

main()
```

This is O(N). Done.

One more consideration: the answer can be large: distinct sum ~ N^3/6 ~ 4.5e15, fits in Python int fine.

I'll finalize.
</thinking>

## Analysis

**Key observation about f(L,R):**

An operation with interval `[l,r]` requires *every* integer `l..r` to be present, so `[l,r]` lies entirely inside the set of present values, hence inside a single maximal run of consecutive integers of that set. So:

- Each maximal run of consecutive present values can be erased in one operation (runs are independent).
- Every value must be erased, and each operation only touches one run ⇒ at least one op per run.

So `f(L,R) = (#distinct values in A[L..R]) − (#pairs v with both v and v+1 present)`.

Thus **answer = Σ distinct-counts − Σ adjacency-pairs**.

**Part 1 (distinct counts):** index `i` is the first occurrence of its value in `[L,R]` iff `L ∈ (prev[i], i]` and `R ≥ i`, so the contribution is `(i − prev[i])·(N − i + 1)`.

**Part 2 (adjacency pairs):** For a fixed `R`, `G(R) = Σ_v min(last[v], last[v+1])` counts pairs `(L,R)` where both `v,v+1` appear. Maintain `T = Σ_v S[v]` with `S[v] = min(last[v], last[v+1])`. When we set `last[u] = i` (a new maximum), only `S[u-1]` and `S[u]` change, and they become `last[u-1]` and `last[u+1]` — O(1) per step. Sentinel indices 0 and n+1 hold 0, so bounds are handled automatically.

Both parts fit in a single O(N) loop. Verified on all three samples (16, 23, 129).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))

    last = [0] * (n + 3)   # last occurrence of value v
    S = [0] * (n + 3)      # S[v] = min(last[v], last[v+1])
    T = 0                  # sum of S[v]
    total = 0              # sum of distinct counts over all subarrays
    pair = 0               # sum over subarrays of #adjacent value pairs present

    i = 0
    for u in A:
        i += 1
        # subarrays where i is the first occurrence of A[i]
        total += (i - last[u]) * (n - i + 1)

        lu1 = last[u-1]
        lup = last[u+1]
        # update T: only S[u-1] and S[u] change
        T += lu1 + lup - S[u-1] - S[u]
        S[u-1] = lu1       # min(last[u-1], i) = last[u-1]
        S[u] = lup         # min(i, last[u+1]) = last[u+1]
        last[u] = i

        pair += T          # T = number of (L,R) pairs ending at i containing some (v,v+1)

    sys.stdout.write(str(total - pair) + "\n")

main()
```