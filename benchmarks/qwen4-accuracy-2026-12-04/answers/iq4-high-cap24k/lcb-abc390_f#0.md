<thinking>
We need to understand f(L,R).

We have a sequence on blackboard. Operation: choose l ≤ r such that every integer from l through r appears at least once on the blackboard. Erase all integers from l to r that are on the blackboard. Repeat until blackboard empty. Minimize number of operations.

Hmm. Let's think. The set of distinct values on blackboard is S. The operation requires [l,r] ⊆ S. Erasing all values in [l,r] present. So effectively we partition S into contiguous "blocks" of integers? Actually each operation removes a contiguous range of values from S. But the number of operations equals... hmm, we can also do partial? Let's think: each operation removes all occurrences of values in [l,r] currently present. So after operations, all values are removed. The minimum number of operations: We need to cover S by intervals [l_1,r_1], ..., [l_k,r_k] each contained in S... but wait, since values removed in order, an operation could use an interval not fully contained in original S but still contained in current S ⊆ original S. So actually intervals must be subsets of S always. Hmm, so we need to cover S with intervals each of which is a subset of S, i.e., contiguous runs of integers in S. The minimum number of such intervals needed to cover S is exactly the number of maximal contiguous runs of integers in S.

Wait but that gives f depends only on the set of distinct values, not the order or duplicates. Let's check: (1,3,1,4): S = {1,3,4}. Maximal runs: {1}, {3,4}. So 2 operations. Correct. f(2,4): subsequence 3,1,4 → S={1,3,4} → 2. Correct. f(1,1): S={1} → 1. Sum for N=4, A=1 3 1 4:

Let's compute all pairs:
(1,1): {1} → 1
(1,2): {1,3} → runs: {1},{3} → 2
(1,3): {1,3} → 2
(1,4): {1,3,4} → 2
(2,2): {3} → 1
(2,3): {3,1} → 2
(2,4): {1,3,4} → 2
(3,3): {1} → 1
(3,4): {1,4} → 2
(4,4): {4} → 1
Sum = 1+2+2+2+1+2+2+1+2+1 = 16. Yes! Matches.

Check sample 2: N=5, A=3 1 4 2 4. Answer 23.

Let's verify with the "number of maximal contiguous runs of distinct values" hypothesis quickly... Actually wait, is it that simple? Hmm, but then the problem would be easy-ish but still needs efficient computation. Let me check sample 2.

A = 3 1 4 2 4. Distinct value sets for each subarray:

Let me define for each (L,R), the count of maximal runs in S_{L,R}.

Alternative: number of runs = |S| - (number of adjacent pairs (v, v+1) both in S). So f(L,R) = |distinct set| - #(pairs v such that v and v+1 both present).

Sum over all pairs = sum of number of distinct values over all subarrays - number of (subarray, v) pairs with v, v+1 both present.

Let's verify sample 2: distinct count sums. A = [3,1,4,2,4].

Number of distinct values summed over subarrays. Let's compute contributions: For each value v, count subarrays containing v. Positions: 3 at pos1; 1 at pos2; 4 at pos3,5; 2 at pos4.

But "distinct count" counts each value once per subarray that contains it. So sum = sum over v of (# subarrays containing v) — but that's not distinct count; that's the number of subarrays where v appears at least once, which IS the contribution to total distinct count. Yes: sum over subarrays |S| = sum over v (number of subarrays containing at least one occurrence of v). Hmm, but careful: distinct count is number of distinct values present, so contribution of value v is number of subarrays containing v. Yes.

Number of subarrays containing at least one occurrence: total subarrays N(N+1)/2 = 15 minus subarrays with no occurrence.

For value 3 (pos1): subarrays avoiding pos1: L=2..5: subarrays within [2,5]: 4*5/2=10. So containing = 15-10 = 5.
For value 1 (pos2): subarrays avoiding pos2: left part [1,1] (1 element) and right part [3,5] (3 elements): 1 + 6 + 1*3 = wait subarrays entirely within [1,1]: 1; entirely within [3,5]: 6; spanning across pos2 but avoiding? No—any subarray containing pos2 is avoided... subarrays avoiding pos2 are those within [1,1] or [3,5]: 1 + 6 = 7. So containing = 8.
For value 4 (pos 3,5): subarrays containing at least one of pos3,pos5. Total 15 minus subarrays with neither. Subarrays avoiding both 3 and 5: within [1,2]: 3 (L=1..2 with R<L): pairs (1,1),(2,2),(1,2) = 3; within [4,4]: 1. Total 4. So containing = 11.
For value 2 (pos4): subarrays avoiding pos4: within [1,3]: 6; within [5,5]: 1 → 7. Containing = 8.

Total distinct sum = 5+8+11+8 = 32.

Now number of (subarray, v) with v and v+1 both present: pairs (1,2): v=1. subarrays containing both pos2 (value1) and pos4 (value2): L ≤ 2, R ≥ 4: 2 * 2 = 4. Pair (2,3): values 2 at pos4 and 3 at pos1: subarrays containing both pos1 and pos4: L=1, R≥4: R in {4,5} → 2. Pair (3,4): value 3 at pos1 and value 4 at pos3,5: subarrays containing pos1 and (pos3 or pos5): L=1, R≥3: R in {3,4,5} → 3. Pair (4,5): value 4 present at pos3 or 5 and value 5 absent → 0.

Total pairs = 4 + 2 + 3 + 0 = 9. So f sum = 32 - 9 = 23. Matches sample 2!

Let's sanity-check sample 3 mentally? That'd be tedious. Let's trust.

Hmm wait, but is the minimum number of operations really the number of maximal runs? Consider blackboard with values {1,2,3,1}. We can do (l,r)=(1,3) in one op. Runs = 1. Good. Consider {1, 3}: 2 ops. But could we do it in... no.

Hmm, but wait: what about the possibility of an operation with l > r? No, l ≤ r required.

Hmm, but consider a subtlety: the operation erases all integers from l through r "that are on the blackboard" — that's the values in [l,r]. So indeed, minimum ops = number of maximal contiguous runs in S. Actually more precisely, we need minimum number of intervals ⊆ S covering S = number of maximal runs. Yes, because each maximal run must be covered, and each interval covers parts of at most... hmm, an interval contained in S lies within a single maximal run. So we need at least one interval per run, and one per run suffices. Correct.

But wait — the problem seems too simple for a "hard" problem. Let me re-read the problem.

"Choose integers l, r with l ≤ r such that every integer from l through r appears at least once on the blackboard."

Hmm, maybe there's a constraint I'm missing. Let me recheck sample 3 with this formula.

A = 5 1 10 9 2 5 6 9 1 6, N=10. Expected 129.

Total subarrays = 55. Compute sum of distinct counts minus pairs count.

Let me compute distinct sum: sum over v of # subarrays containing at least one occurrence of v.

Positions (1-indexed):
5: 1, 6
1: 2, 9
10: 3
9: 4, 8
2: 5
6: 7, 10

Compute for each value, number of subarrays containing at least one occurrence.

General approach: count subarrays containing at least one occurrence = total - subarrays with no occurrence. Alternatively, use formula: for each occurrence position p (sorted), number of subarrays where p is the first occurrence... Let's do: for occurrence list p_1<...<p_k, count = sum over i of (p_i - p_{i-1}) * (N - p_i + 1) with p_0 = 0. Let's verify: subarrays whose first occurrence is p_i: L in (p_{i-1}, p_i], R ≥ p_i. That gives (p_i - p_{i-1}) * (N - p_i + 1). Yes.

Value 5: positions 1, 6. 
- i=1: (1-0)*(10-1+1)=1*10=10
- i=2: (6-1)*(10-6+1)=5*5=25
Total 35.

Value 1: positions 2, 9.
- (2-0)*(10-2+1)=2*9=18
- (9-2)*(10-9+1)=7*2=14
Total 32.

Value 10: position 3: (3)*(8)=24.

Value 9: positions 4, 8:
- 4*(10-4+1)=4*7=28
- (8-4)*(10-8+1)=4*3=12
Total 40.

Value 2: position 5: 5*(10-5+1)=5*6=30.

Value 6: positions 7, 10:
- 7*(10-7+1)=7*4=28
- (10-7)*(10-10+1)=3*1=3
Total 31.

Sum distinct = 35+32+24+40+30+31 = 192.

Now pairs (v, v+1) both present: values present in A: {1,2,5,6,9,10}. Pairs: (1,2), (5,6), (9,10). Also (2,3)? 3 not present. (6,7)? no. (10,11)? no.

Pair (1,2): positions of 1: {2,9}; positions of 2: {5}. Subarrays containing at least one 1 and the 2 at pos5: need L ≤ min(occurrences of 1 that are ≤ ... ) hmm. Count subarrays containing pos5 and at least one of {2,9}. Since pos5 and 9 are both 1-occurrences: subarrays containing pos5: L≤5, R≥5. Containing at least one 1: either L ≤ 2 or R ≥ 9. So count = # (L,R) with L≤5≤R and (L≤2 or R≥9). Total with L≤5,R≥5: 5*6=30. Subtract those with L≥3 and R≤8: L in 3..5 (3), R in 5..8 (4) → 12. So 30-12=18.

Pair (5,6): positions of 5: {1,6}; positions of 6: {7,10}. Count subarrays containing a 5 and a 6. Let's count complement or directly. Let's think: subarray [L,R] contains at least one of {1,6} and at least one of {7,10}.

Enumerate over the "witness" pairs: We can count by considering: contains (1 or 6) and contains (7 or 10).

Let me count using inclusion: Let A = event contains 1 or 6; B = contains 7 or 10. Count = |A ∩ B|.

Alternative: iterate over L from 1 to 10 and compute minimal R for each.

For each L, let firstOcc5(L) = smallest position ≥ L among {1,6}; firstOcc6(L) = smallest ≥ L among {7,10}. Then need R ≥ max(firstOcc5, firstOcc6). Count = N - max + 1 if both exist.

L=1: first5=1, first6=7 → max=7 → R ≥7 → count=4.
L=2: first5=6, first6=7 → max=7 → 4.
L=3: 6,7 → 7 → 4.
L=4: 6,7 → 4.
L=5: 6,7 → 4.
L=6: 6,7 → 4.
L=7: first5 = none? 5's at 1,6; both < 7. So no. Count 0.
L=8,9,10: 0.
Total = 4*6 = 24.

Pair (9,10): positions of 9: {4,8}; of 10: {3}. Subarrays containing pos3 and at least one of {4,8}: L ≤ 3 ≤ R. Contains 4 or 8: since 3 and 4 adjacent: if R ≥ 4, contains 4. L≤3 always. So condition: R ≥ 4 (or R ≥ 8). Count: L in 1..3, R ≥ 4 → 3 * 7 = 21. Hmm, R from 4 to 10 = 7 values. So 21.

Total pairs = 18 + 24 + 21 = 63. 192 - 63 = 129. Matches!

Great, so the answer = sum over subarrays of (number of distinct values) - sum over v of (number of subarrays containing both v and v+1).

Now compute efficiently for N up to 3e5.

Part 1: sum over v of # subarrays containing v: easy as described, O(N).

Part 2: for each v from 1 to N-1, let P = positions of v, Q = positions of v+1. Count subarrays containing at least one from P and at least one from Q.

Count = ? Standard approach: Let p be positions of v sorted, q positions of v+1 sorted. Number of subarrays containing at least one element of P and at least one of Q.

We can compute: number of (L,R) pairs such that ∃ p ∈ P with L ≤ p ≤ R and ∃ q ∈ Q with L ≤ q ≤ R.

Approach: For each R, define for value v: last occurrence of v ≤ R: lv(R). For value w=v+1: last occurrence ≤ R: lw(R). Hmm, but condition "contains both" — for a fixed R, the set of L such that [L,R] contains at least one v and at least one v+1 is L ≤ min(lv(R), lw(R)) if both exist. Because [L,R] contains a v iff L ≤ last occurrence of v ≤ R. Yes! So count for fixed R = min(lv(R), lw(R)) if both exist else 0 (L ranges from 1 to min).

So total = sum over R of min(last_v(R), last_{v+1}(R)) when both exist.

We can compute this for all v in O(N) total? Naively for each v, we iterate over R from 1..N: O(N^2). Too slow. But total work is bounded: For each v, the positions where either v or v+1 occur matter. We can compute using merging: iterate over the merged sorted list of positions of v and v+1. Between consecutive "events", the min last-occurrence value stays constant. So work per v is O(|P| + |Q|). Total over all v: sum over v of (|P_v| + |P_{v+1}|) = O(2N) = O(N). 

Let me formalize: For value v with positions p_1<...<p_k, and w=v+1 with positions q_1<...<q_m. We want sum over R=1..N of min(lastv(R), lastw(R)) where undefined → 0.

Sweep: maintain cur_v = 0, cur_w = 0. As R increases, they update at event positions. The function min(cur_v, cur_w) is constant on intervals between events. Let's process: use a pointer approach over merged events sorted by position. Between events, R goes from some value to next-1, with constant min value m; add m * (length of interval).

Simplest: create a merged sorted list of (position, which). Then iterate: prev = 0, and current values cv=0, cw=0. For each event at position x: the interval R ∈ [prev+1, x] hmm—actually at R = x the value updates. Let's do: process events in order; before processing event at position x, the current min value m applies for R from prev_end+1 to x-1? Careful: at R = x, the update happens (position x belongs to v or w, so last occurrence becomes x). Let's define: interval R ∈ [prev+1, x] with updated values after processing event... Simpler: iterate over "segments".

Implementation:
```
i = 0; j = 0; cv = 0; cw = 0; prev = 0; total = 0
events = sorted list of all positions in P ∪ Q, each with tag.
for x in events:
    # for R in [prev+1, x-1], min value is min(cv, cw) — but careful: cv, cw are last occurrences as of R = x-1... 
```
Hmm, let's define cv = last occurrence of v strictly less than current R... Let me just do:

```
cv = cw = 0
prev = 0
total = 0
for each event (x, tag) in increasing order:
    # R from prev+1 to x-1: min(cv, cw) constant? Actually at R = x-1, cv and cw are last occurrences ≤ x-1, which equals current cv, cw since no events in (prev, x).
    m = min(cv, cw)
    if x-1 >= prev+1: total += m * (x-1 - prev)
    # now process R = x: update
    if tag == v: cv = x
    else: cw = x
    m = min(cv, cw)
    # R = x contributes m (but we handle by extending the segment)
    prev = x
    ... 
```
Hmm, this gets messy. Cleaner: build list of segments. Let events be positions with tags. Process:

```
cv = 0; cw = 0; prev = 0; total = 0
idx = 0
events: list of (pos, tag)
for (pos, tag) in events:
    if pos > prev + 1... 
```
Actually simplest: iterate over R from prev+1 to pos with value min(cv_after_events_upto_R). Hmm.

Alternative approach: think of it as: the min value changes only at event positions. Let me just do:

```
prev = 0
cv = 0; cw = 0
for (pos, tag) in events:
    if tag == v: cv = pos
    else: cw = pos
    m = min(cv, cw)
    total += m * (pos - prev)
    prev = pos
# tail
total += min(cv, cw) * (N - prev)
```
Check: for R in (prev, pos], i.e., R = prev+1..pos, the min is min(cv, cw) after updating cv (or cw) at pos. Is that right? For R in [prev+1, pos-1], no events of v or w occur, so last occurrence ≤ R equals cv_before (which equals... after update cv = pos if tag==v, else cv unchanged = cv_before). Hmm, that's the issue: for R < pos, the last occurrence should be cv_before, not pos.

Wait but if tag == v and pos is an occurrence of v, then for R in [prev+1, pos-1], cv is cv_before, and cw is cw_before. Then min(cv_before, cw_before). But my code sets cv=pos then computes min(pos, cw_before) for the whole range [prev+1, pos]. That's wrong for R < pos.

Hmm, but does it matter? Let's think again. Actually consider: min(cv, cw) where cv = last occurrence ≤ R of v, cw = last occurrence ≤ R of w. The count for R is min(cv, cw) if both > 0 else 0.

Note that if tag == v at pos, then cv = pos and min(pos, cw) — for R < pos, min(cv_before, cw_before). Hmm, but note cw ≤ pos-1 always? Not necessarily: cw could be > R. E.g., w occurs at pos+5. Then for R in [prev+1, pos-1], cw = cw_before which is < prev+1? No...

Let me reconsider. Since prev is the previous event position, and events are all positions of v or w. For R in [prev+1, pos-1], there are no events, so last occurrences ≤ R: cv = cv_before, cw = cw_before, where cv_before is the last event position ≤ prev with tag v (or 0), similarly cw_before.

So I need to handle: the value min(cv_before, cw_before) applies for R in [prev+1, pos-1] — that's the "gap" — and then at R = pos, min(cv_after, cw_after).

Let me restructure:

```
cv = cw = 0
prev = 0  # last event position processed
total = 0
for (pos, tag) in events:
    m0 = min(cv, cw)
    total += m0 * (pos - prev - 1)   # R from prev+1 to pos-1
    if tag == v: cv = pos
    else: cw = pos
    # R = pos contributes min(cv, cw) which includes pos as one of them; count 1 for R=pos
    total += min(cv, cw)
    prev = pos
total += min(cv, cw) * (N - prev)
```
Wait, but I merged "R=pos" into a separate line with count 1. Then the tail: R from prev+1 to N with value min(cv,cw) → multiply by (N - prev). Good. But careful: the "R = pos" line adds min(cv,cw)*1 and then tail adds (N-prev). Combined for R=pos..N? No, R=pos handled separately then tail covers prev+1..N. Fine.

Actually simpler: handle each R individually in terms of segments:
- After processing event at pos, cv/cw updated. Then for R = pos: value = min(cv,cw).
That's what we have. OK.

Total complexity O(total events) = O(sum over v of (cnt[v] + cnt[v+1])) = O(2N). Good.

Total sum: sum_v over 1..N-1. Also need to handle values not present (cnt 0) — then no events, total contribution 0.

Edge: careful with min(cv,cw) when one is 0 → min = 0 → contributes 0. Good.

Now Part 1: sum over v of #subarrays containing v = sum over occurrences p_i of (p_i - p_{i-1}) * (N - p_i + 1) with p_0 = 0.

Wait, let me double check that formula: For occurrences p_1 < p_2 < ... < p_k. Subarrays whose first occurrence of v is p_i: L ∈ (p_{i-1}, p_i] → p_i - p_{i-1} choices; R ∈ [p_i, N] → N - p_i + 1 choices. Sum over i gives total # subarrays containing at least one v. Yes.

Sum of part 1 could be computed also as sum over v of cnt-based. Fine.

Answer = part1 - part2.

Let's double check magnitude: part1 up to ~N^3/... For N=3e5 with all distinct values, part1 = sum over positions... For A = permutation, part1 = sum_{v} (N(N+1)/2 - subarrays avoiding v). Hmm, max is about N * N^2/2? For all same value, part1 = N(N+1)/2 = ~4.5e10. For all distinct: each value appears once, part1 = sum over v of p*(N-p+1) ~ N^3/6 = 4.5e15. Part 2 = 0 then. Python handles big ints fine.

Now let's write efficient code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    A = list(map(int, A))
    
    # positions lists per value
    # part1
    total = 0
    last = [0]*(n+2)
    # iterate positions to accumulate part1
    # For each occurrence p_i of v: (p_i - last[v]) * (n - p_i + 1); then set last[v] = p_i
    for i, p in enumerate(A, 1):
        total += (p - last[p]) * (n - p + 1)
        last[p] = i  # index; note p is the value here... careful with naming
```
Oops: `p` is the value, and index is i. Let me rewrite:

```
    occ_count = [0]*(n+2)
    part1 = 0
    lastpos = [0]*(n+2)
    idx = 0
    for idx in range(1, n+1):
        v = A[idx-1]
        part1 += (idx - lastpos[v]) * (n - idx + 1)
        lastpos[v] = idx
        occ_count[v] += 1
```

Then part2: for each v with occ_count[v] > 0 and occ_count[v+1] > 0 (v from 1 to n-1), compute sum over R of min(lastv(R), lastw(R)).

To do this efficiently, I need positions lists. Let's build positions lists:

```
    pos = [[] for _ in range(n+2)]
    for idx in range(1, n+1):
        pos[A[idx-1]].append(idx)
```
That's O(N) but with list overhead. Alternative: use a linked-list/next-array approach, or sort by (value, index) — since we iterate indices increasing, appending gives sorted lists.

Then for part2, for each v in 1..n-1 where both lists nonempty:
merge two sorted lists.

```
    part2 = 0
    for v in range(1, n):
        P = pos[v]; Q = pos[v+1]
        if not P or not Q: continue
        i = j = 0
        cv = cw = 0
        prev = 0
        lp = len(P); lq = len(Q)
        while i < lp or j < lq:
            if j >= lq or (i < lp and P[i] < Q[j]):
                x = P[i]; i += 1
                cv = x
                tagv = True
            else:
                x = Q[j]; j += 1
                cw = x
                tagv = False
            m0 = min(cv_before...)
```
Hmm careful with ordering: gap contribution first with old values, then update, then R=pos.

```
            # gap
            old = cv if cv < cw else cw
            part2 += old * (x - prev - 1)
            if tagv: cv = x
            else: cw = x
            part2 += cv if cv < cw else cw
            prev = x
        part2 += (cv if cv < cw else cw) * (n - prev)
```

This is O(total events) which is fine, but pure Python with ~6e5 iterations total should be OK (sum over v of (|P_v|+|P_{v+1}|) ≤ 2N = 6e5). Plus loop overhead of range(1,n) with list checks: 3e5 iterations. Fine.

Actually, we could speed up: instead of merging lists, note the following simpler characterization? Let's just go with merging.

Hmm, but maybe there's an even simpler formula for part2 to speed up. Let's think: sum over R of min(lastv(R), lastw(R)).

Alternative: sum over R of min = sum over t ≥ 1 of #{R : lastv(R) ≥ t and lastw(R) ≥ t} = sum over t≥1 #{R: [t..R] contains v and w}? Hmm, lastv(R) ≥ t means there's an occurrence of v in [t, R]. So count = # of (R, t) pairs with t ≤ R such that [t,R] contains at least one v and at least one w. Hmm, that's a different counting but equivalent. Not simpler.

Let's just do the merge. Total operations maybe ~1.5e6 basic loop iterations in Python — fine (under a second or two).

Actually, we can avoid building position lists entirely and instead do a different approach: process events as a single pass. Hmm, but grouping by (value, index) requires sorting. Since we append in increasing index order, lists are naturally sorted. Building lists for n+2 values: memory 3e5 ints in lists — fine.

Let me also double-check the claim about f once more with a trickier example: A = [1,2,1,2,3]. S = {1,2,3} → runs = 1 → f = 1. Indeed one operation (1,3) erases everything. Yes.

Another: A = [2,1,4]. S={1,2,4}. runs: {1,2},{4} → 2.

Hmm OK. But wait, there might be subtlety: could an operation be applied where [l,r] contains a value not on the blackboard? The condition says every integer from l through r appears at least once on the blackboard, so no.

So the formula holds.

Hmm, but this problem seems to be from AtCoder ABC... Let me recall. "Erase all integers from l through r" — This looks like ABC 372 or similar... Actually I recall a problem "Count Alternating Occurrences"? Not sure. Let me just double check with sample 3 — verified. Good.

Let me now double-check part1/part2 with sample 1: A = [1,3,1,4], n=4.
part1: idx=1, v=1: (1-0)*(4-1+1)=1*4=4; lastpos[1]=1.
idx=2, v=3: (2-0)*(3)=6; total 10.
idx=3, v=1: (3-1)*(4-3+1)=2*2=4; total 14.
idx=4, v=4: (4-0)*(1)=4; total 18.
part1 = 18.
part2: v=1: P=[1,3], Q=[2]. events: 1(v),2(w),3(v).
- x=1: old=min(0,0)=0 → +0*(1-0-1)=0; cv=1; add min(1,0)=0; prev=1.
- x=2: old=min(1,0)=0 → 0*(2-1-1)=0; cw=2; add min(1,2)=1 → total 1; prev=2.
- x=3: old=min(1,2)=1 → 1*(3-2-1)=0; cv=3; add min(3,2)=2 → total 3; prev=3.
- tail: min(3,2)=2 * (4-3)=2 → total 5.
So part2 for v=1 is 5? Let's verify directly: subarrays containing both 1 and 2 — but 2 isn't in A. Wait v+1 = 2 and A has no 2... A = [1,3,1,4]. Values: 1,3,1,4. v=1, w=2: pos[2] empty → skip. I mistakenly used Q=[2] — that's the index 2 (value 3). Let me redo: for v=1, Q = pos[2] = []. Skip. v=2: pos[2]=[] skip. v=3: pos[3]=[2], pos[4]=[4]. Events: 2(v=3 → cv), 4 (w=4 → cw).
- x=2: old=min(0,0)=0*(2-0-1)=1*... =0; cv=2; add min(2,0)=0; prev=2.
- x=4: old=min(2,0)=0 → 0; cw=4; add min(2,4)=2 → total 2; prev=4.
- tail: min(2,4)=2 * (4-4)=0 → 2.
part2 = 2. Answer = 18 - 2 = 16. Correct!

Great.

Now let's also verify sample 2 with code logic mentally — already verified formula gives 23.

Now write final code with attention to performance.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    
    pos = [None]*(n+2)
    part1 = 0
    lastpos = [0]*(n+2)
    for idx in range(1, n+1):
        v = A[idx-1]
        part1 += (idx - lastpos[v]) * (n - idx + 1)
        lastpos[v] = idx
        if pos[v] is None:
            pos[v] = [idx]
        else:
            pos[v].append(idx)
    
    part2 = 0
    for v in range(1, n):
        P = pos[v]
        if not P:
            continue
        Q = pos[v+1]
        if not Q:
            continue
        i = 0; j = 0
        cv = 0; cw = 0; prev = 0
        lp = len(P); lq = len(Q)
        while i < lp and j < lq:
            pi = P[i]; qj = Q[j]
            if pi < qj:
                m = cv if cv < cw else cw
                part2 += m * (pi - prev - 1)
                cv = pi
                part2 += cv if cv < cw else cw
                prev = pi
                i += 1
            else:
                m = cv if cv < cw else cw
                part2 += m * (qj - prev - 1)
                cw = qj
                part2 += cv if cv < cw else cw
                prev = qj
                j += 1
        while i < lp:
            pi = P[i]
            m = cv if cv < cw else cw
            part2 += m * (pi - prev - 1)
            cv = pi
            part2 += cv if cv < cw else cw
            prev = pi
            i += 1
        while j < lq:
            qj = Q[j]
            m = cv if cv < cw else cw
            part2 += m * (qj - prev - 1)
            cw = qj
            part2 += cv if cv < cw else cw
            prev = qj
            j += 1
        part2 += (cv if cv < cw else cw) * (n - prev)
    
    print(part1 - part2)

main()
```

Hmm, note the tail loops can be merged with the main loop by using the "if j >= lq or ..." structure. Let me restructure to a single loop:

```
        while i < lp or j < lq:
            if i < lp and (j >= lq or P[i] < Q[j]):
                ...
            else:
                ...
```

This is fine.

Wait, there's a subtlety: after the last event, min(cv, cw) applies for R from prev+1 to N. But careful: the count for R = the last event position was already added. Yes.

Hmm, let's double check the whole "sum over R" logic once more with an example. A = [1, 2] (n=2), v=1: P=[1], Q=[2]. Events: 1(v), 2(w).
- x=1: m=min(0,0)=0 * (1-0-1)=0; cv=1; add min(1,0)=0; prev=1.
- x=2: m=min(1,0)=0*(2-1-1)=0; cw=2; add min(1,2)=1 → part2=1; prev=2.
- tail: (n - prev) = 0.
part2 = 1: indeed subarrays containing both 1 and 2: only (1,2) → 1. Correct.

part1 for A=[1,2]: idx1 v=1: 1*2=2; idx2 v=2: 2*1=2 → 4. Distinct sum: {1}=1, {1,2}=2, {2}=1 → 4. Correct. Answer 4-1 = 3. Check manually: f(1,1)=1, f(1,2)=1, f(2,2)=1 → 3. Correct.

Now performance: the merge loop total iterations bounded by sum over v of (len(P_v)+len(P_{v+1})) which is at most 2N = 6e5. Each iteration does a handful of operations. Should run in maybe 0.5-1s in Python. Acceptable.

The outer loop over range(1,n) with pos lookups: 3e5 iterations — fast.

Memory: pos list of lists — fine.

One more consideration: the part1 loop with 3e5 iterations — fine.

Could also speed up part1: part1 = sum over v of (# subarrays containing v). Alternative formula: for value v with occurrences, ... current is fine.

Let me also consider: reading input where A might be spread across lines — using split() handles it.

Let me finalize.

Actually, one optimization for the merge: instead of two while loops, use merged approach. I'll write it as described.

Also potential edge case: n=1. Then range(1,n) is empty, part2=0, part1 = 1*1 = 1. Answer 1. Correct.

Final code.

Let me also handle possibility that input has fewer tokens or trailing spaces — fine.

I'll write the final solution.
</thinking>

## Analysis

**Key insight about f(L,R):** An operation needs $[l,r] \subseteq S$ (the set of distinct values present), and erases exactly the values in that range. Any valid interval lies inside one *maximal contiguous run* of integers of $S$, and each maximal run needs its own operation. Hence

$$f(L,R) = (\text{number of maximal contiguous runs of integers in } S_{L,R}) = |S| - \#\{v : v, v+1 \in S\}$$

**Verification with sample 1** (`1 3 1 4`): distinct-sum over all subarrays = 18, pairs $(v,v+1)$ both present: only $(3,4)$ appears in $(1,3),(1,4),(2,3)$... $(2,4)$ → 2 pairs, giving $18-2=16$ ✓.

So the answer is:
$$\sum_{\text{subarrays}} |S| \;-\; \sum_{v}\#\{\text{subarrays containing both } v \text{ and } v+1\}$$

**Part 1:** For value $v$ with occurrences $p_1<\dots<p_k$: $\sum_i (p_i-p_{i-1})(N-p_i+1)$ (subarrays whose *first* occurrence is $p_i$). $O(N)$.

**Part 2:** For fixed $R$, a subarray $[L,R]$ contains $v$ iff $L \le \text{last}_v(R)$, and contains $v+1$ iff $L\le \text{last}_{v+1}(R)$. So the count is $\min(\text{last}_v(R),\text{last}_{v+1}(R))$ (0 if either missing). This min changes only at positions holding $v$ or $v+1$, so sweeping the merged sorted position lists costs $O(|P_v|+|P_{v+1}|)$ — total $O(N)$ over all $v$.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))

    pos = [None]*(n+2)
    lastpos = [0]*(n+2)
    part1 = 0
    for idx in range(1, n+1):
        v = A[idx-1]
        part1 += (idx - lastpos[v]) * (n - idx + 1)
        lastpos[v] = idx
        if pos[v] is None:
            pos[v] = [idx]
        else:
            pos[v].append(idx)

    part2 = 0
    for v in range(1, n):
        P = pos[v]
        if not P:
            continue
        Q = pos[v+1]
        if not Q:
            continue
        i = 0; j = 0
        cv = 0; cw = 0; prev = 0
        lp = len(P); lq = len(Q)
        while i < lp or j < lq:
            if i < lp and (j >= lq or P[i] < Q[j]):
                x = P[i]; i += 1
                m = cv if cv < cw else cw
                part2 += m * (x - prev - 1)
                cv = x
                part2 += cv if cv < cw else cw
            else:
                x = Q[j]; j += 1
                m = cv if cv < cw else cw
                part2 += m * (x - prev - 1)
                cw = x
                part2 += cv if cv < cw else cw
            prev = x
        part2 += (cv if cv < cw else cw) * (n - prev)

    sys.stdout.write(str(part1 - part2) + "\n")

main()
```