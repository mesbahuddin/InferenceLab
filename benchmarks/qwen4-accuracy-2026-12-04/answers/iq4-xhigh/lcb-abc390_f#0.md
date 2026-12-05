<thinking>
We need to understand f(L,R).

We have a sequence. We need to erase all elements. An operation: choose l ≤ r such that every integer from l through r appears at least once on the blackboard (among the remaining ones). Erase all occurrences of values in [l, r].

Minimum number of operations.

Key insight: Each operation removes a contiguous range of values [l,r] that all appear. Since the set of remaining values only shrinks... Let's think.

Actually the minimum number of operations: think of the final structure. Let's think of the distinct values in A[L..R]. Consider the values present. Hmm.

Classic: This is AtCoder ABC ... Let me recall. "Erase all integers from l through r" — hmm.

Let's think: Let S be the set of distinct values in the interval. Each operation removes an interval [l,r] of values, requires all those values present. The operations partition? Not necessarily a partition — but we can assume WLOG that the operations form a partition of the value set into consecutive intervals? Hmm, actually operations are on the blackboard of remaining integers. An operation erases all occurrences of values in [l,r] present. After erasing, values in [l,r] are gone. Two operations could... Since all values in [l,r] must appear, and after the op they're all erased, the intervals [l,r] chosen across operations must be disjoint? Not exactly—wait: suppose op1 removes [1,3], op2 could then choose [2,5]? No, requires values 2..5 present, but 2 and 3 are erased. So no value can be used twice. Hence the intervals used are pairwise disjoint intervals of values. And each interval [l_i, r_i] used must consist only of values that appear (present at the time, which is the same as in the original since values used are disjoint and each is used once... well, a value in [l,r] present initially; it's erased by that operation since it's in the range; yes since intervals are disjoint, no earlier op removed them).

So essentially: we choose a set of disjoint intervals of values, each interval [l,r] such that all of l..r appear in A[L..R] (as distinct values? they must appear at least once), and their union covers all distinct values in A[L..R]. Wait, we need to erase all integers, so all values present must be covered by the union of intervals. Actually values not covered remain, so union must cover all distinct values in the range.

So minimize number of intervals [l_1,r_1],...,[l_k,r_k], pairwise disjoint, each is a "full block" (all values in it present in A[L..R]), and union covers all distinct values present.

Hmm, we want minimum k. Given the set of distinct values present in A[L..R], we need to cover them by disjoint intervals each of which is entirely present. Maximal present intervals (maximal runs of consecutive integers all present) — the minimum number is... Since intervals are disjoint and each must be contained in a maximal run of present values. The minimal number of disjoint intervals covering all present values: for each maximal run of present values of length m, we need at least... we can cover the run with 1 interval (the whole run) since the whole run is present. So minimal is the number of maximal runs of consecutive present values! Wait but that's it? Covering: each maximal run can be covered by one interval equal to the run. So k = number of maximal runs (blocks of consecutive integers all present).

Hmm but wait, is that right? Consider A[L..R] distinct values = {1,2,3,5,6}. Runs: [1,3], [5,6] → 2 operations. Yes.

But hold on — is the "every integer from l through r appears at least once" satisfied at the time of the operation? Since intervals are disjoint and order of operations can be arbitrary, yes each interval's values are all present until its own operation.

So f(L,R) = number of maximal blocks of consecutive integers in the set of distinct values of A[L..R].

Check sample 1: A = 1 3 1 4.
(1,4): values {1,3,4}: blocks {1}, {3,4} → 2. ✓.
(2,4): values {3,1,4} = {1,3,4} → 2 ✓.
(1,1): {1} → 1. Total sum should be 16.

Let's verify quickly: pairs:
(1,1): {1} →1
(1,2): {1,3} → 2
(1,3): {1,3} → 2
(1,4): {1,3,4} → 2
(2,2): {3} →1
(2,3): {3,1} → 2
(2,4): {3,1,4} → 2
(3,3): {1} →1
(3,4): {1,4} → 2
(4,4): {4} →1
Sum: 1+2+2+2+1+2+2+1+2+1 = 16 ✓.

Great.

Now we need sum over all L,R of number of blocks.

Number of blocks = number of "block starts" = number of distinct values v in the set such that v-1 is not in the set. So sum over v of #{(L,R) : v appears in A[L..R] and v-1 does not appear in A[L..R]}.

For v=1: count pairs where 1 appears (since 0 doesn't exist). For v ≥ 2: count pairs where v appears and v-1 doesn't.

Now let's compute. Let's think in terms of: for each value v, let P_v = sorted positions of v. For a pair (L,R), v appears iff exists position p with L ≤ p ≤ R.

Let's define for each pair (L,R) with L ≤ R: v appears iff ... Let's use complement: Let's count pairs (L,R) where v appears and v-1 doesn't.

Approach: For each L, let's think of R varying. Hmm, N up to 3e5, so we need O(N log N) or O(N).

Alternative approach: count blocks directly. Let's think of standard technique.

Let me think: For a fixed L, as R increases, the set of distinct values grows. The number of blocks changes: adding value A_R. If A_R - 1 already present and A_R + 1 not present → blocks +1. If A_R -1 present and A_R+1 present → blocks stays (merge two blocks into one). If A_R-1 not present and A_R+1 present → +1. If neither present → +1. So blocks increases by 1 unless A_R-1 and A_R+1 both present, in which case it stays the same... wait if both present, merging: the block count decreases by... Let's think: adding value x, where x-1 present (belongs to some block ending at x-1) and x+1 present (block starting at x+1). Then those two blocks merge into one → blocks count stays same (since we added x, new potential +1 but merge -1 → net 0). If only x-1 present: net +1. If only x+1 present: net +1. If neither: +1.

So f(L,R) = number of positions p in [L,R] such that A_p's "merge condition" doesn't hold... but careful: it's for the sequence from L, adding values one at a time. Adding A_L first always creates a new block. So f(L,R) = 1 + #{R' in (L, R] : when adding A_{R'}, both A_{R'}-1 and A_{R'}+1 were already present in A[L..R'-1]}.

Hmm, this is like counting: for each R', count of L such that both A_{R'}-1 and A_{R'}+1 appear in A[L..R'-1] and A_{R'} does not appear... wait A_{R'} might appear earlier too (duplicates). If A_{R'} already appeared, adding it doesn't change anything. So condition: A_{R'}-1 present in A[L..R'-1], A_{R'}+1 present in A[L..R'-1], and A_{R'} not present in A[L..R'-1].

So total answer = sum over (L,R) of [1 + contributions]. Total pairs = N(N+1)/2 base, plus contributions.

Contribution: for each pair (L, R') with L < R' ≤ N, with conditions above. Number of L for which: L ≤ (something). Let's define:
- prev1(R') = last position p < R' with A_p = A_{R'} - 1 (or 0/none)
- prev2(R') = last position p < R' with A_p = A_{R'} + 1
- prevsame = last position p < R' with A_p = A_{R'}

Condition: L ≤ min(prev1, prev2) and L > prevsame. So number of valid L = max(0, min(prev1, prev2) - prevsame) where prevsame = 0 if none, prev1/prev2 = 0 if none (then min = 0, so 0 valid).

Wait: L ranges 1..min(prev1,prev2) and L must be > prevsame. So count = max(0, min(prev1,prev2) - prevsame).

But careful: if A_{R'} appears before R', then adding it does nothing (no change). If it doesn't appear, prevsame = 0 effectively... but actually the condition "A_{R'} not present in A[L..R'-1]" with L ≤ min(prev1,prev2). Since prevsame could be > min(prev1,prev2)? Hmm, if A_{R'} appears at position prevsame which is after both prev1 and prev2... but then min(prev1,prev2) - prevsame < 0 → count 0. Correct.

Hmm wait, but there's subtlety: what if A_{R'} = A_{R'}-1? impossible. What about A_{R'} = 1? Then A_{R'}-1 = 0 doesn't exist → prev1 = 0 → count 0, correct.

So the algorithm: iterate R' from 1 to N, maintain last occurrence positions of each value. For each R', compute prev1 = last[A_v - 1], prev2 = last[A_v + 1], prevsame = last[A_v] where v = A_{R'}. Then add max(0, min(prev1,prev2) - prevsame). Total answer = N(N+1)/2 + sum of these.

Wait but base count: f(L,L) = 1 for each L, and we counted 1 for each pair. So total = number of pairs (L,R) = N(N+1)/2, plus contributions for each R' > L.

Let's verify with sample 1: A = [1,3,1,4] (1-indexed).
last = array of zeros.
R'=1: v=1, prev1 = last[0] = 0, prev2 = last[2] = 0, prevsame = last[1] = 0. min=0, count = 0-0 = 0. Update last[1]=1.
R'=2: v=3, prev1 = last[2]=0 → count 0. Update last[3]=2.
R'=3: v=1, prev1 = last[0]=0 → 0. Update last[1]=3.
R'=4: v=4, prev1 = last[3] = 2, prev2 = last[5] = 0, prevsame = last[4]=0. min(2,0)=0 → 0.
Total sum contributions = 0. Answer = 4*5/2 = 10. But expected 16! That's wrong.

Hmm, so my block counting is wrong. Let me recheck.

Hmm. (1,2) = {1,3} → blocks {1},{3} → 2. So adding 3 to {1} increased blocks by 1 — correct. (1,3) = {1,3,1} — set same. f = 2. Hmm, in my formula, f(1,3) should be 2. Let's recount base: pairs (L,R) with L ≤ R: base 1 each = 10 pairs, and contributions... but f(1,2)=2 means contribution 1 for R'=2, L=1. Let me recheck: at R'=2, v=3, prev1 = last position with value 2 = none → 0. So condition fails: A_{R'}-1 = 2 not present. Right, when adding 3 to {1}: only x-1=2 present check... x+1 = 4 also not present. Neither present → +1 block. Right! My condition was wrong. Adding a value always increases blocks by 1 unless BOTH neighbors present (merge). Let me redo.

Adding value x to set S (x not in S): if x-1 ∈ S and x+1 ∈ S → blocks unchanged (two blocks merge with x into one). Otherwise blocks +1? Let's check: if x-1 ∈ S, x+1 ∉ S: new block? x joins the block ending at x-1 → +0! Wait no. Hmm.

Blocks are maximal runs. If x-1 ∈ S and x+1 ∉ S, then adding x extends the block that ended at x-1, so block count unchanged. If x-1 ∉ S and x+1 ∈ S, adds x extends block starting at x+1 → unchanged. If neither, new block → +1. If both, two blocks merge into one via x → -1 + ... wait: before adding, block ending at x-1 and block starting at x+1 are separate (x not in S). After adding x, they merge into one block. So count decreases by 1? No: count is the same number of blocks but... Let's count: before, there were blocks B1 (ending at x-1) and B2 (starting at x+1), that's 2 blocks. After, they form 1 block. So block count decreases by 1! That can't be—block count is non-decreasing as we add elements... Hmm, no! Adding elements to a set: the set of distinct values grows, and blocks (maximal runs of consecutive integers in the set) can merge? Yes! Consider S = {1, 3}: blocks {1},{3} = 2. Add 2: {1,2,3}: 1 block. So blocks decreased. Right, that's fine — the number of blocks isn't monotonic.

OK so f(L,R) is not simply monotonic in R. My approach needs revision.

Hmm. But the sum over all (L,R) — let's reconsider.

f(L,R) = number of v distinct in A[L..R] with v-1 ∉ A[L..R] (block starts).

Sum = Σ_v #{(L,R): v ∈ set, v-1 ∉ set}.

Let's compute this. For each value v, count pairs (L,R) such that value v appears somewhere in A[L..R] and v-1 appears nowhere in A[L..R].

Let's define for value u = v-1: positions list Pos(u). The condition "v-1 not in A[L..R]" means [L,R] contains no position of u, i.e., L and R lie within a gap between consecutive occurrences of u. And "v appears": [L,R] contains at least one position of v.

So: given the occurrences of u = v-1 partition the array into gaps (intervals of indices with no u), and positions of v: for each pair of consecutive occurrences of u at positions p < q (meaning gap = [p+1, q-1]), count pairs (L,R) with p+1 ≤ L ≤ R ≤ q-1 that contain at least one position of v.

Similarly for the prefix before first occurrence of u: gap = [1, p1-1], and suffix after last occurrence: [p_last+1, N].

If v-1 doesn't exist as a value at all (v = 1 case: u = 0), then the whole array is the gap, count pairs containing at least one v.

Total complexity: Σ over v of (#positions of v-1 + 1 + #positions of v). Σ over v of #positions of v-1 = N, Σ #positions of v = N. So total O(N). 

Let's formalize: For each value w from 1 to N+1 (w = v-1, v ranges 1..N so w ranges 0..N-1):

Count = number of pairs (L,R) within a gap G = [a,b] (with a ≤ b) that contain at least one occurrence of v.

To count pairs within [a,b] containing at least one occurrence of value v: Let the positions of v inside [a,b] be p_1 < p_2 < ... < p_k. Count of pairs (L,R) with a ≤ L ≤ R ≤ b that contain at least one p_i = total pairs in [a,b] minus pairs containing none. Alternatively: sum over i of (p_i - p_{i-1}) * (p_{i+1} - p_i) where p_0 = a-1, p_{k+1} = b+1. That's the standard formula: for each occurrence i, count pairs where i is the first occurrence in [L,R]: L ranges (p_{i-1}, p_i], R ranges [p_i, p_{i+1}) → (p_i - p_{i-1}) * (p_{i+1} - p_i).

So total = Σ_i (p_i - prev_p) * (next_p - p_i) where prev_p = a-1 (or previous occurrence of v before gap... no, just a-1) and next_p = b+1.

Actually, a simpler way: combine. Let the positions of v be all positions q_1 < q_2 < ... < q_m. For each gap boundary: define for each occurrence q_j: left = previous occurrence of u before q_j (or a = 0 if none... hmm), right = next occurrence of u after q_j (or b = N+1 if none). Then the occurrence q_j is "first occurrence in [L,R]" requires L ≤ q_j and R ≥ q_j and [L,R] avoids u: L > left_bound where left_bound = max occurrence of u that is < ... hmm, careful: we need L such that no u in [L,R]. Since R ≥ q_j > left(u position), any u position ≤ ... Let's just say: for occurrence q_j of v, define Lmin = last position of u that is < q_j... Hmm actually we need [L,R] ∩ Pos(u) = ∅ and q_j is the first v in [L,R].

Let me define: prev_u(q_j) = largest position of u less than q_j (0 if none), next_u(q_j) = smallest position of u greater than q_j (N+1 if none). Also prev_v(q_j) = largest position of v less than q_j (0 if none), next_v(q_j) = smallest position of v greater than q_j (N+1 if none).

For [L,R] to contain no u: need L > prev_u(q_j)?? Not exactly, because R could extend past next_u? No—if L ≤ prev_u position and R ≥ q_j then that u position is in [L,R]. But if L > prev_u(q_j) and R < next_u(q_j) then no u in [L,R]. But R ≥ q_j so we need R < next_u(q_j). Also need R ≥ q_j: since q_j < next_u(q_j) always (positions distinct). Hmm, but also u positions between q_j and R must be excluded: those are > q_j so handled by R < next_u(q_j).

So constraints: L ∈ (prev_u(q_j), ...], R ∈ [..., next_u(q_j)). And q_j is the first v in [L,R]: L > prev_v(q_j) and R < next_v(q_j)? Hmm, but we want to count pairs containing at least one v, so counting each pair once by its first v occurrence. So: L ∈ (max(prev_u(q_j), prev_v(q_j)), q_j], R ∈ [q_j, min(next_u(q_j), next_v(q_j))).

Wait, but next_v(q_j) vs next_u(q_j): if next_u < next_v, then R is limited by next_u; that's fine. If next_v < next_u then R limited by next_v (so that q_j is the first v in [L,R]).

Hmm, but is prev_v(q_j) relevant? If L ≤ prev_v(q_j) and L > prev_u(q_j)... then the pair might contain an earlier v. But that earlier v is in the same gap (no u in between? hmm, not necessarily). Let's just carefully: we're counting pairs (L,R) that contain at least one occurrence of v and no occurrence of u. Assign to each such pair its leftmost occurrence q_j of v in [L,R]. Then L ∈ (prev_v(q_j), q_j], R ∈ [q_j, next_v(q_j)). Plus no-u condition: L > prev_u(q_j)?? Hmm, the no-u condition involves all of [L,R], not just relative to q_j. But since all u positions in [L,R]: positions < q_j that are ≥ L, and positions > q_j that are ≤ R. So we need L > prev_u_global_before... Let me define: prev_u(q_j) = largest u-position < q_j; if L ≤ prev_u(q_j) then that u is in [L,R] (since L ≤ prev_u < q_j ≤ R) → violates. So need L > prev_u(q_j). Similarly next_u(q_j) = smallest u position > q_j; need R < next_u(q_j).

So combined: L ∈ (max(prev_u(q_j), prev_v(q_j)), q_j], R ∈ [q_j, min(next_u(q_j), next_v(q_j))).

Hmm wait, is that right? What if there's a u position between L and q_j that's not prev_u... no, prev_u is the largest u position < q_j, so if L > prev_u then no u in [L, q_j). Good. And u positions in (q_j, R]: need R < next_u. Good.

But wait — there's an issue: what if prev_v(q_j) < prev_u(q_j) but the v occurrence prev_v(q_j) is in a different gap... it doesn't matter, since we take max. Actually hold on: we need L > prev_v(q_j) to ensure q_j is the first v. But if L ≤ prev_v(q_j) but prev_v(q_j) is outside [L,R]? No, prev_v(q_j) ≥ L would mean it's inside [L,R] as long as ≤ R which holds. OK.

So the count for value v (as a block start, given u = v-1 not present) is:

Σ_{q ∈ Pos(v)} (q - max(prev_u(q), prev_v(q))) * (min(next_u(q), next_v(q)) - q)

where prev = 0 sentinel and next = N+1 sentinel.

Hmm, careful with edge: prev sentinel should be 0 and next sentinel N+1. But wait — L ranges from 1 to N, R from 1 to N. With sentinels 0 and N+1, L can be 1..q, R can be q..N. Correct.

Complexity: for each v in 1..N, iterate over Pos(v) → total N iterations, each needing prev_u(q), next_u(q), prev_v(q), next_v(q). prev_v and next_v: easily computed while iterating over Pos(v) in order. prev_u(q) and next_u(q): need for each position q, the previous and next occurrence of value q-1's value... i.e., for position q with A_q = v, we need prev/next occurrence of value v-1.

We can precompute for each position q: prevU[q] = largest p < q with A_p = A_q - 1 (0 if none), nextU[q] = smallest p > q with A_p = A_q - 1 (N+1 if none). This can be computed with arrays last[v], next[v] scanning.

Compute prevU: scan q from 1 to N: prevU[q] = last[A_q - 1] (if A_q - 1 ≥ 1 else 0); then set last[A_q] = q.
Compute nextU: scan q from N down to 1: nextU[q] = nxt[A_q - 1] (else N+1); then set nxt[A_q] = q. (Using array "nxt" meaning next occurrence of that value.)

Then for each value v, we need positions of v sorted with prev_v, next_v. We can build lists of positions per value by bucket sort. Then iterate.

Total answer = Σ_{v=1}^{N} Σ_{q ∈ Pos(v)} (q - max(prevU[q], prev_v(q))) * (min(nextU[q], next_v(q)) - q).

Let me verify with sample 1: A = [1,3,1,4], N=4.
Positions: 1: [1,3], 3: [2], 4: [4].

prevU: 
q=1: A=1, A-1=0 → prevU[1]=0; last[1]=1.
q=2: A=3, A-1=2 → last[2]=0 → prevU[2]=0; last[3]=2.
q=3: A=1, 0 → prevU[3]=0; last[1]=3.
q=4: A=4, 3 → last[3]=2 → prevU[4]=2; last[4]=4.

nextU: (using nxt array, next occurrence of value x after position q)
q=4: A=4, need value 3: nxt[3] = 0 initially → hmm, careful: we should set nxt after processing. Scan from N down:
Initially all nxt = N+1 (or 0 meaning none). Let's use INF = N+1 = 5.
q=4: A_4=4, need value 3: nxt[3]=5 → nextU[4]=5; then set nxt[4]=4.
q=3: A=1, need 0 → nextU[3]=5; set nxt[1]=3.
q=2: A=3, need 2: nxt[2]=5 → nextU[2]=5; set nxt[3]=2.
q=1: A=1, need 0: nextU[1]=5; set nxt[1]=1.

Now compute contributions:
v=1: Pos = [1,3]. prev_v/next_v for pos 1: prev=0, next=3. For pos 3: prev=1, next=5.
 pos 1: (1 - max(prevU[1]=0, 0)) * (min(nextU[1]=5, 3) - 1) = (1-0)*(3-1) = 1*2 = 2.
 pos 3: (3 - max(prevU[3]=0, prev_v=1)) * (min(nextU[3]=5, next_v=5) - 3) = (3-1)*(5-3) = 2*2 = 4.
 Total v=1: 6.
v=3: Pos=[2]. prev=0, next=5. prevU[2]=0, nextU[2]=5. → (2-0)*(5-2) = 2*3 = 6.
v=4: Pos=[4]. prev=0,next=5. prevU[4]=2, nextU[4]=5. → (4 - max(2,0))*(min(5,5)-4) = 2*1 = 2.
Total = 6+6+2 = 14. Hmm, expected 16.

Hmm, that doesn't match. Let me recompute f values directly: earlier I computed sum = 16 with the block interpretation. Let me recompute via block-start counting.

Blocks: for each (L,R), f = number of maximal runs. Let me recompute all pairs:
A = [1,3,1,4].
(1,1): {1} → 1
(1,2): {1,3} → 2
(1,3): {1,3} → 2
(1,4): {1,3,4} → 2 (blocks {1},{3,4})
(2,2): {3} → 1
(2,3): {1,3} → 2
(2,4): {1,3,4} → 2
(3,3): {1} → 1
(3,4): {1,4} → 2
(4,4): {4} → 1
Total = 1+2+2+2+1+2+2+1+2+1 = 16.

Now count block starts: value 1 appears in pairs (1,1),(1,2),(1,3),(1,4),(2,3),(2,4),(3,3),(3,4) = 8 pairs, and 1-1=0 never present → each is a block start → 8.
Value 3: appears in (1,2),(1,3),(1,4),(2,2),(2,3),(2,4) = 6 pairs; block start iff 2 ∉ set — 2 never appears → all 6 are block starts → 6.
Value 4: appears in (1,4),(2,4),(3,4),(4,4) = 4 pairs; 3 ∈ set in all of these? (1,4) has 3 → yes. (2,4) has 3 → yes. (3,4): {1,4} — 3 not present → block start. (4,4): {4} → block start. So value 4 contributes 2.
Total = 8 + 6 + 2 = 16 ✓.

So my per-position formula gave 6+6+2 = 14, but correct is 8+6+2=16. So the formula for v=1 is wrong: it should count 8 pairs (all pairs containing 1), but I got 6. Let me recheck.

Pairs containing value 1: (1,1),(1,2),(1,3),(1,4),(2,3),(2,4),(3,3),(3,4) → 8. My formula: positions of 1 are 1 and 3.
pos 1: (q - max(prevU,prev_v)) * (min(nextU,next_v) - q) = (1-0)*(3-1)=2 → pairs with first v occurrence at pos 1: (1,1),(1,2) → 2 ✓.
pos 3: (3 - max(prevU[3], prev_v=1)) * (min(nextU[3], next_v=5) - 3) = (3-1)*(5-3) = 4 → pairs whose first 1-occurrence is at pos 3: (2,3),(2,4),(3,3),(3,4) → 4 ✓.
Total 6?? But 2+4 = 6, and actual count is 8. Let me recount actual pairs containing 1: L=1: R=1,2,3,4 → 4 pairs. L=2: R=3,4 (contains 1 at position 3) → 2 pairs. L=3: R=3,4 → 2 pairs. L=4: none. Total 4+2+2 = 8.

Pairs with first occurrence at pos 1: L=1, R ∈ {1,2,3,4} = 4 pairs. Hmm, my formula gave (1-0)*(3-1) = 2, limiting R < next_v = 3, i.e., R ∈ {1,2}. That's because pairs (1,3) and (1,4) have their first occurrence of value 1 at pos 1, but I used next_v to restrict. That's the bug: the "first occurrence" restriction should be on L only, not on R. Let me redo.

Right: For counting pairs containing at least one v, assign each pair to its FIRST occurrence q_j. Then L ∈ (prev_v(q_j), q_j] and R ∈ [q_j, N] — no restriction from next_v! Because the pair's first v occurrence is q_j regardless of how far R goes. But then the no-u condition: we need no u in [L,R] where R can go beyond next_v... but then if next_u(q_j) < ... hmm, the constraint R < next_u(q_j) still holds (any u after q_j must be excluded). But wait, if R extends beyond next_u(q_j), that's disallowed. So:

L ∈ (max(prev_u(q_j), prev_v(q_j)), q_j], R ∈ [q_j, next_u(q_j) ).

Hmm, but hold on. Is that consistent? Consider u occurrence between q_j and R... yes handled. And u occurrences before q_j handled by L > prev_u(q_j). And v occurrence before q_j: L > prev_v(q_j). Good. So:

count_v = Σ_{q ∈ Pos(v)} (q - max(prevU[q], prevV(q))) * (nextU[q] - q).

Let me recheck v=1: pos 1: (1-0)*(5-1) = 4 ✓. pos 3: (3 - max(prevU[3]=0, prevV=1))*(nextU[3]-3) = (3-1)*(5-3)=4 ✓. Total 8 ✓.
v=3: pos 2: (2 - max(0,0))*(nextU[2]-2) = 2*3 = 6 ✓.
v=4: pos 4: (4 - max(prevU[4]=2, 0))*(nextU[4]-4) = 2*(5-4) = 2 ✓.
Total 16 ✓ 

Hmm wait, but is there double counting? Consider: two different positions q_j, q_k of v in the same "gap" — the pair assigned to q_j has L > prev_v(q_j)... For q_j < q_k in same gap: pairs assigned to q_k require L > prev_v(q_k) ≥ q_j... wait prev_v(q_k) ≥ q_j so L > q_j, so [L,R] doesn't contain q_j. Good, no double count. And pairs assigned to q_j with L ≤ prev_v(q_j) excluded. But could such a pair (containing q_j's earlier occurrence too) be counted by q_k? The pair with L ≤ prev_v(q_j) and R ≥ q_j: hmm, if such a pair contains no u and R... Let's think: pair [L,R] contains at least one v and no u. Its first v occurrence is unique, say q_m. Then L ≤ q_m means... L > prev_v(q_m) since q_m is the first v in [L,R] (any v position ≥ L and ≤ R is ≥ q_m; positions < L irrelevant). Yes so L > prev_v(q_m) holds automatically. And R ≥ q_m, R < next_u(q_m) (no u in [L,R]). And L > prev_u(q_m). So it's counted in q_m's term. And conversely, any pair counted in q_m's term: L ∈ (max(prev_u, prev_v), q_m], R ∈ [q_m, next_u). Then [L,R] contains q_m, no u (positions of u < q_m: all < L since L > prev_u; positions > q_m: all ≥ next_u > R). And no v before q_m in [L,R] since L > prev_v(q_m). So q_m is the first v. Good, bijection. 

But careful about the "next_u(q_m)" being possibly less than q_m? No, next_u > q_m by definition (positions of u ≠ positions of v since u = v-1 ≠ v).

Also note: prev_v(q_m) — for the first occurrence, prev_v = 0.

Great, so formula: answer = Σ_{v=1}^{N} Σ_{q: A_q = v} (q - max(prevU[q], prevV[q])) * (nextU[q] - q).

Let's double check with sample 2: A = [3,1,4,2,4], expected 23.

Compute prevU (prev occurrence of A_q - 1):
last[] all 0.
q=1: A=3, need 2: last[2]=0 → prevU=0; last[3]=1.
q=2: A=1, need 0 → 0; last[1]=2.
q=3: A=4, need 3: last[3]=1 → prevU[3]=1; last[4]=3.
q=4: A=2, need 1: last[1]=2 → prevU[4]=2; last[2]=4.
q=5: A=4, need 3: last[3]=1 → prevU[5]=1; last[4]=5.

nextU (next occurrence of A_q - 1), N=5, INF=6:
nxt[] all 6.
q=5: A=4 need 3: nxt[3]=6 → nextU[5]=6; set nxt[4]=5.
q=4: A=2 need 1: nxt[1]=6 → nextU[4]=6; set nxt[2]=4.
q=3: A=4 need 3: nxt[3]=6 → nextU[3]=6; set nxt[4]=3.
q=2: A=1 need 0: nextU[2]=6; set nxt[1]=2.
q=1: A=3 need 2: nxt[2]=4 → nextU[1]=4; set nxt[3]=1.

Now compute per value:
v=1: positions [2]. prevV=0, nextV=6. prevU[2]=0, nextU[2]=6. → (2-0)*(6-2) = 2*4 = 8.
v=2: positions [4]. prevV=0,nextV=6. prevU[4]=2, nextU[4]=6. → (4-2)*(6-4)= 2*2=4.
v=3: positions [1]. prevV=0,nextV=6. prevU[1]=0, nextU[1]=4. → (1-0)*(4-1) = 3.
v=4: positions [3,5]. pos 3: prevV=0, nextV=5; prevU[3]=1, nextU[3]=6 → (3 - max(1,0))*(6-3) = 2*3 = 6. pos 5: prevV=3, nextV=6; prevU[5]=1, nextU[5]=6 → (5 - max(1,3))*(6-5) = (5-3)*1 = 2. Total v=4: 8.
Sum = 8+4+3+8 = 23 ✓ 

Let's also sanity check sample 3 mentally? That's harder; trust the derivation. Actually let me just quickly code it and mentally... maybe I'll trust. Let's do a quick computation for sample 3 to be safe? A = [5,1,10,9,2,5,6,9,1,6], N=10, expected 129.

Positions: 1: [2,9]; 2: [5]; 5: [1,6]; 6: [7,10]; 9: [4,8]; 10: [3].

prevU[q] = prev occurrence of A_q - 1:
q=1: A=5 → need 4: none → 0. last[5]=1.
q=2: A=1 → need 0 → 0. last[1]=2.
q=3: A=10 → need 9: none → 0. last[10]=3.
q=4: A=9 → need 8: none → 0. last[9]=4.
q=5: A=2 → need 1: last[1]=2 → prevU[5]=2. last[2]=5.
q=6: A=5 → need 4: none → 0. last[5]=6.
q=7: A=6 → need 5: last[5]=6 → prevU[7]=6. last[6]=7.
q=8: A=9 → need 8: none → 0. last[9]=8.
q=9: A=1 → 0. last[1]=9.
q=10: A=6 → need 5: last[5]=6 → prevU[10]=6. last[6]=10.

nextU: INF=11. nxt all 11.
q=10: A=6 need 5: nxt[5]=11 → nextU[10]=11; nxt[6]=10.
q=9: A=1 need 0: 11 → nextU[9]=11; nxt[1]=9.
q=8: A=9 need 8: 11 → nextU[8]=11; nxt[9]=8.
q=7: A=6 need 5: nxt[5]=6 → nextU[7]=6; nxt[6]=7.
q=6: A=5 need 4: 11 → nextU[6]=11; nxt[5]=6.
q=5: A=2 need 1: nxt[1]=2 → nextU[5]=2; nxt[2]=5.
q=4: A=9 need 8: 11 → nextU[4]=11; nxt[9]=4.
q=3: A=10 need 9: nxt[9]=4 → nextU[3]=4; nxt[10]=3.
q=2: A=1 need 0: 11 → nextU[2]=11; nxt[1]=2.
q=1: A=5 need 4: 11 → nextU[1]=11; nxt[5]=1.

Now contributions:
v=1: pos 2: prevV=0,nextV=9; prevU=0, nextU=11 → (2-0)*(11-2)=2*9=18. pos 9: prevV=2, prevU=0 → (9-2)*(11-9)=7*2=14. Total 32.
v=2: pos 5: prevV=0; prevU=2, nextU=2 → (5-2)*(2-5) = 3*(-3) = negative! Problem.

Hmm, nextU[5] = 2 which is less than q=5. That's because value 1 occurs at position 2 < 5. Wait, nextU[q] should be the next occurrence of value A_q - 1 AFTER position q. Let me recheck: q=5, A_5=2, need value 1 after position 5. Positions of 1: 2 and 9. So next occurrence after 5 is 9, not 2. I made an error in the backward scan: at q=5, nxt[1] should have been updated to 2 only when processing position 2, which happens later in the backward scan. So nxt[1] at time of q=5 is 9 (set at q=9 processing). Let me redo the backward scan properly.

Backward scan q = N down to 1, nxt[x] = smallest position ≥ q with A = x, initially (before processing q) nxt[x] = smallest position > q... Let's define: process q from N downto 1: at step q, nxt[] contains next occurrence of x at positions ≥ q+1? Let's do: before the loop, nxt[x] = INF. At step q: nextU[q] = nxt[A_q - 1] (which is the next occurrence of A_q-1 at position > q, since we haven't set nxt[A_q] yet and we set nxt after). Hmm, but occurrences of value A_q - 1 at positions between q+1 and N: those would have been recorded when processing positions q+1..N. Since nxt is updated for value A_p at step p with nxt[A_p] = p, the invariant after processing p is: nxt[x] = min position ≥ p... no. Let's re-examine: at step q we set nxt[A_q] = q. Since we go backwards, after processing q, nxt[x] = smallest position ≥ q with A = x. Yes: if we processed positions N, N-1, ..., q, and set nxt[A_p] = p for each, then nxt[x] = the smallest such p ≥ q, correct. And at step q (before setting nxt[A_q]), nxt[x] = smallest position ≥ q+1 with A = x. Good. So for q=5, A=2, nxt[1] = smallest position ≥ 6 with A=1 → position 9. So nextU[5] = 9. I made arithmetic error above. Let me redo:

Backward scan:
q=10: A=6. nextU[10] = nxt[5] (positions ≥ 11 with value 5) = INF=11. Set nxt[6]=10.
q=9: A=1. nextU[9] = nxt[0] = 11. Set nxt[1]=9.
q=8: A=9. nextU[8] = nxt[8] = 11. Set nxt[9]=8.
q=7: A=6. nextU[7] = nxt[5] = 11 (no 5 after 7; positions of 5 are 1 and 6). = 11. Set nxt[6]=7.
q=6: A=5. nextU[6] = nxt[4] = 11. Set nxt[5]=6.
q=5: A=2. nextU[5] = nxt[1] = 9. Set nxt[2]=5.
q=4: A=9. nextU[4] = nxt[8] = 11. Set nxt[9]=4.
q=3: A=10. nextU[3] = nxt[9] = 4. Set nxt[10]=3.
q=2: A=1. nextU[2] = nxt[0] = 11. Set nxt[1]=2.
q=1: A=5. nextU[1] = nxt[4] = 11. Set nxt[5]=1.

OK so nextU[1] = 11, nextU[2] = 11, nextU[3] = 4, nextU[4] = 11, nextU[5] = 9, nextU[6] = 11, nextU[7] = 11, nextU[8] = 11, nextU[9] = 11, nextU[10] = 11.

Contributions:
v=1 (pos 2, 9): 
 pos 2: prevV=0, prevU[2]=0 → L factor = 2 - 0 = 2; R factor = nextU[2] - 2 = 11-2 = 9 → 18.
 pos 9: prevV=2, prevU[9]=0 → 9-2 = 7; nextU[9] - 9 = 11-9 = 2 → 14. Total 32.
v=2 (pos 5): prevV=0, prevU[5]=2 → 5-2=3; nextU[5]-5 = 9-5 = 4 → 12.
v=5 (pos 1,6):
 pos 1: prevV=0, prevU[1]=0 → 1; nextU[1]-1 = 11-1=10 → 10.
 pos 6: prevV=1, prevU[6]=0 → 6-1=5; nextU[6]-6 = 11-6 = 5 → 25. Total 35.
v=6 (pos 7,10):
 pos 7: prevV=0, prevU[7]=6 → 7-6=1; nextU[7]-7 = 11-7=4 → 4.
 pos 10: prevV=7, prevU[10]=6 → 10-7=3; nextU[10]-10 = 1 → 3. Total 7.
v=9 (pos 4,8):
 pos 4: prevV=0, prevU[4]=0 → 4; nextU[4]-4 = 11-4=7 → 28.
 pos 8: prevV=4, prevU[8]=0 → 8-4=4; nextU[8]-8 = 3 → 12. Total 40.
v=10 (pos 3): prevV=0, prevU[3]=0 → 3; nextU[3]-3 = 4-3 = 1 → 3.

Total: 32+12+35+7+40+3 = 129 ✓ 

Now implement efficiently in Python for N up to 3e5. Straightforward with lists.

Implementation:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    INF = n+1
    # prevU and nextU
    prevU = [0]*n  # 0-indexed positions? Let's use 0-indexed with sentinel -1 and n.
    ...
```

Let's use 0-indexed positions 0..n-1, sentinels: prev = -1, next = n. Then L from max(prevU, prevV)+1 ... to q; number of choices = q - max(prevU,prevV). R choices = nextU - q. Same formula.

Code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    A = [int(x) for x in A]
    # bucket positions per value
    # last occurrence arrays
    last = [0]*(n+2)   # 0 means none (since positions 1..n)
    prevU = [0]*(n+1)  # 1-indexed positions, prevU[q] for q in 1..n
    # Actually compute prevU array
    prevU = [0]*(n+1)
    last = [0]*(n+2)
    for i in range(1, n+1):
        v = A[i-1]
        prevU[i] = last[v-1] if v-1 >= 1 else 0
        last[v] = i
    nextU = [n+1]*(n+1)
    nxt = [n+1]*(n+2)
    for i in range(n, 0, -1):
        v = A[i-1]
        nextU[i] = nxt[v-1] if v-1 >= 1 else n+1
        nxt[v] = i
    # positions per value, in increasing order
    # build via counting sort
    cnt = [0]*(n+2)
    for v in A:
        cnt[v] += 1
    # compute offsets
    head = [0]*(n+3)
    s = 0
    for v in range(1, n+2):
        head[v] = s
        s += cnt[v]
    pos_list = [0]*n
    fill = head[:]  # copy
    for i in range(1, n+1):
        v = A[i-1]
        pos_list[fill[v]] = i
        fill[v] += 1
    ans = 0
    for v in range(1, n+1):
        st = head[v]; en = head[v] + cnt[v]
        if st == en: continue
        prevpos = 0
        for idx in range(st, en):
            q = pos_list[idx]
            pu = prevU[q]
            pv = prevpos
            m = pu if pu > pv else pv
            ans += (q - m) * (nextU[q] - q)
            prevpos = q
    print(ans)
main()
```

Note: head indexing — cnt array of size n+2, values 1..n so head up to n. Careful with head array size and loop bounds.

Wait: for value v, nextU[q] uses value v-1, and prevU[q] uses v-1. That's fine, independent of v loop.

Optimization: avoid explicit bucket by iterating over positions and grouping by value differently. Alternative approach: iterate over v from 1..n, and maintain pointer? Actually simpler: for each v, we need positions of v. Instead of bucket sort, we could compute per-position contribution and sum:

ans = Σ_{q=1}^{n} (q - max(prevU[q], prevV[q])) * (nextU[q] - q), where prevV[q] = last occurrence of A_q before q, nextU as defined. And we don't even need grouping by value! Because the formula only involves per-position quantities: prevV[q] = last occurrence of A_q before q (which we compute in the forward scan), nextU[q] computed in backward scan. So:

ans = Σ_q (q - max(prevU[q], prevV[q])) * (nextU[q] - q)

where prevV[q] = last[A_q] before update (0 if none), and prevU[q] = last[A_q - 1] before update.

That's much simpler — no buckets needed! Let's double-check with sample 1: 
q=1: v=1, prevV=0, prevU=0 → max=0 → (1-0)*(nextU[1]-1) = 1*(5-1)=4.
q=2: v=3, prevV=0, prevU[2]=0 → (2-0)*(nextU[2]-2)=2*(5-2)=6.
q=3: v=1, prevV=1, prevU[3]=0 → max=1 → (3-1)*(5-3)=2*2=4.
q=4: v=4, prevV=0, prevU[4]=2 → max=2 → (4-2)*(5-4)=2*1=2.
Total 4+6+4+2 = 16 ✓.

And sample 2: 
q=1: v=3, prevV=0, prevU=0 → 1*(nextU[1]-1)=1*(4-1)=3.
q=2: v=1, prevV=0, prevU=0 → 2*(6-2)=8.
q=3: v=4, prevV=0, prevU[3]=1 → max=1 → (3-1)*(nextU[3]-3)=2*(6-3)=6.
q=4: v=2, prevV=0, prevU[2]=2 → (4-2)*(nextU[4]-4)=2*(6-4)=4.
q=5: v=4, prevV=3, prevU[5]=1 → max=3 → (5-3)*(6-5)=2.
Total 3+8+6+4+2 = 23 ✓.

Great. So a single loop suffices. Implementation in Python with arrays.

Final code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    N1 = n + 1
    prevU = [0] * (n + 1)
    prevV = [0] * (n + 1)
    nextU = [N1] * (n + 1)
    last = [0] * (n + 2)
    # forward
    for i in range(1, n + 1):
        v = A[i - 1]
        if v > 1:
            prevU[i] = last[v - 1]
        prevV[i] = last[v]
        last[v] = i
    nxt = [N1] * (n + 2)
    for i in range(n, 0, -1):
        v = A[i - 1]
        if v > 1:
            nextU[i] = nxt[v - 1]
        nxt[v] = i
    ans = 0
    for i in range(1, n + 1):
        m = prevU[i]
        pv = prevV[i]
        if pv > m:
            m = pv
        ans += (i - m) * (nextU[i] - i)
    sys.stdout.write(str(ans) + "\n")
main()
```

Note prevV[i] is always ≤ i-1 and nextU[i] > i always. Also (i-m) > 0 always since m ≤ prevV ≤ i-1. Good.

Performance: N=3e5, three loops — fine in Python (~ maybe 0.5s). Could optimize using zip etc. Let's keep it reasonably fast; maybe combine loops. It's fine.

Let me micro-optimize a bit: use arrays and local variables.

Actually, we can combine: compute contributions after computing arrays. Fine.

Edge case: n=1 → answer 1.

Let me also double check the claim that f(L,R) = number of maximal runs. One more consideration: the operation requires choosing l ≤ r with all integers l..r appearing. Could a smarter strategy use fewer ops than number of runs? We argued operations correspond to disjoint value-intervals covering all present values, each interval entirely present. Each run needs at least... hmm, a single interval can span at most one run (since a present interval must be within a maximal run — because if it contains a value not present... wait, an interval [l,r] where all of l..r present is exactly a subset of a maximal run). So each interval lies within one run, and each run's values must all be covered, so each run needs ≥ 1 interval. Hence k ≥ #runs. And #runs achievable. ✓.

But hold on: could an operation use an interval that includes values not currently present? No, by the requirement. So the argument holds.

Also one subtlety: could it ever be beneficial for two intervals to overlap? We showed values can't be reused, so intervals are disjoint in values. Right.

Done. Let me write final answer with some speed optimization.

I'll write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    N1 = n + 1
    prevU = [0]*(n+2)
    prevV = [0]*(n+2)
    nextU = [N1]*(n+2)
    last = [0]*(n+2)
    for i in range(n):
        v = A[i]
        pv = last[v]
        prevV[i+1] = pv
        prevU[i+1] = last[v-1] if v > 1 else 0
        last[v] = i+1
    nxt = [N1]*(n+2)
    for i in range(n-1, -1, -1):
        v = A[i]
        nextU[i+1] = nxt[v-1] if v > 1 else N1
        nxt[v] = i+1
    ans = 0
    for i in range(1, n+1):
        m = prevU[i]
        pv = prevV[i]
        if pv > m: m = pv
        ans += (i - m) * (nextU[i] - i)
    print(ans)

main()
```

Note last[v-1] with v=1 → last[0] which is 0 anyway; and nxt[0] = N1. So no branch needed actually since values are ≥ 1 and last[0] stays 0 and nxt[0] stays N1. Simplify.

Final answer.
</thinking>

## Analysis

**Understanding f(L,R):** An operation picks an interval of values $[l,r]$ where all of $l,\dots,r$ are present, and erases them. Since erased values are gone forever, the chosen intervals across operations must be **pairwise disjoint** in value space. An interval $[l,r]$ whose values are all present lies entirely inside one *maximal run* of consecutive present values. So we need at least one interval per maximal run, and one interval per maximal run suffices (take the whole run).

$$f(L,R) = \#\{\text{maximal runs of consecutive integers in the distinct-value set of } A_L..A_R\}$$

Check on sample 1: `1 3 1 4`, $(1,4)\to\{1\},\{3,4\}\to 2$ ✓, and total $=16$ ✓.

**Summing:** A run start is a value $v$ present with $v-1$ absent. So
$$\sum f = \sum_v \#\{(L,R): v\in S,\ v-1\notin S\}$$

For a fixed $v$, assign each valid pair to the **leftmost occurrence** $q$ of $v$ inside $[L,R]$. Let $u=v-1$. Then:
- no $u$ before $q$ inside $[L,R]$ ⟹ $L > \text{prev}_u(q)$,
- no $u$ after $q$ inside $[L,R]$ ⟹ $R < \text{next}_u(q)$,
- $q$ is leftmost occurrence of $v$ ⟹ $L > \text{prev}_v(q)$.

These conditions are exactly a bijection, so:
$$\text{answer} = \sum_{q=1}^{N} \big(q - \max(\text{prev}_u(q), \text{prev}_v(q))\big)\cdot\big(\text{next}_u(q) - q\big)$$
where $u=A_q-1$, $\text{prev}_v(q)$ = last occurrence of $A_q$ before $q$ (0 if none), $\text{next}_u(q)=N+1$ if none.

Verified on all three samples (16, 23, 129). This is $O(N)$.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))
    N1 = n + 1

    prevU = [0] * (n + 2)
    prevV = [0] * (n + 2)
    nextU = [N1] * (n + 2)

    last = [0] * (n + 2)          # last[x] = last position with value x (0 = none)
    for i in range(n):
        v = A[i]
        p = i + 1
        pv = last[v]
        prevV[p] = pv
        prevU[p] = last[v - 1] if v > 1 else 0
        last[v] = p

    nxt = [N1] * (n + 2)          # nxt[x] = next position with value x (n+1 = none)
    for i in range(n - 1, -1, -1):
        v = A[i]
        p = i + 1
        nextU[p] = nxt[v - 1] if v > 1 else N1
        nxt[v] = p

    ans = 0
    for i in range(1, n + 1):
        m = prevU[i]
        pv = prevV[i]
        if pv > m:
            m = pv
        ans += (i - m) * (nextU[i] - i)

    sys.stdout.write(str(ans) + "\n")

main()
```