<thinking>
Standard DP with capping at 2.

dp[j] = number of ways to match B[0..j-1], capped at 2.

dp[0] = 1, for each a in A, for j from M down to 1: if B[j-1]==a: dp[j] += dp[j-1], cap at 2.

Answer: dp[M] >= 2.

Complexity O(N*M) which is too slow for 2e5 * 2e5. Need faster.

Hmm, N up to 2e5, M up to 2e5, and M <= N. O(NM) worst case 4e10 — too slow.

Standard approach: cap values at 2 to keep small, but the DP is still O(NM). Need a better approach.

Common trick: if any dp value is >= 2 for some index, then... Actually there's a known technique: the number of matching subsequences is large quickly. Actually a known approach: dp values capped at 2, and use the observation that once two ways exist at some position, then... hmm, still need to check if it extends to full B.

Alternative: Let's think. Let f[j] = number of ways to match B[0..j-1] as subsequence of A (prefix ending anywhere). Let's define dp incrementally over A. There's a known technique using bitsets? Actually the answer is "Yes" iff count >= 2. Counting exactly could be astronomically large, but capped at 2.

Hmm, but O(NM) with capping... For typical test constraints (this is ABC 239 or similar... Actually this is ABC 213 E? Let me recall: "AtCoder ABC 236 ... " Hmm. Let me think: This looks like AtCoder ABC 239 or "Typical" problem. Actually I recall problem "Subsequence" from ABC... Let me think about the intended solution.

Intended solution is likely O(N*M/64) with bitset? Hmm, but with capping at 2 you can't do bitset directly.

Wait—maybe the intended solution: dp with capping at 2 is O(N*M) which for N,M ≤ 2e5 would be 4e10, too slow. So there must be something smarter.

Actually I recall a problem: ABC 234 ... Hmm. Let's think about the actual intended solution.

Key insight: If there are ≥ 2 subsequences matching B, we want to detect that. Consider computing greedily: match B against A leftmost (first occurrence greedy). That gives positions p_1 < p_2 < ... < p_M. There are ≥2 subsequences iff there exists another matching. Standard: count via DP but with capping.

Alternative approach: think of it as: number of ways ≥ 2 iff there exists an index i such that we can match B using positions... Let's think: For each j from 1..M, define greedy leftmost matching L_j (positions of B_1..B_j greedily as early as possible), and greedy rightmost matching R_j (positions greedily as late as possible). Then the number of ways is ≥ 2 iff there's some flexibility. Actually the standard result: the number of ways ≥ 2 iff there exists j such that we can match B_1..B_{j-1} with the j-th element at a position different from... Hmm.

Better: There are at least two distinct subsequences iff there exist positions i1 < i2 < ... < iM and j1 < ... < jM with A[i_k] = B_k, A[j_k] = B_k, and the two tuples differ. Two tuples differ iff there is some k where they differ. Equivalently, there's some index t such that the pair (i_t, j_t) with i_t < j_t and there's a matching where one uses i_t and the other uses j_t... 

Simplest correct approach: count of ways = sum over choices; there are ≥ 2 ways iff there exists a "swap" — i.e., there exists a position p in A and an index k such that A[p] = B[k] and we can match B_1..B_{k-1} using positions before p (with count ≥ 1... hmm).

Let me think of a cleaner characterization: The number of ways ≥ 2 iff there exist k with 1 ≤ k ≤ M and positions such that... Let's use DP: dp[j] = number of ways to match prefix B[1..j] using all of A consumed... Standard DP: dp[j] after processing all A = number of subsequences.

Let's define cnt[j] = number of ways to match B[1..j] as subsequence of A. We want to know if cnt[M] ≥ 2.

Approach with capping and early termination: The observation is that dp values become large... no, actually not necessarily. E.g., A = 1 1 ... 1 (n times), B = 1 1 ... 1 (m times) → count = C(n,m) which is ≥ 2 typically. Hmm, but if dp[j] ≥ 2 for some j and dp[M-j]... hmm.

Let me think about the O(N*M) issue. Maybe with capping at 2, we can use numpy for the DP over j dimension: for each element a in A, we need dp[j] += dp[j-1] for j where B[j-1]==a. Using numpy: let idx be the array of positions in B where B[j] == a (as numpy array). Then dp[idx+1] += dp[idx]. But that has aliasing issues (in-place read-modify-write with fancy indexing: numpy handles duplicate indices in a weird way, but here indices idx+1 may overlap with idx if consecutive positions in B equal a). Indeed if B has consecutive equal values, idx contains consecutive ints, so idx+1 overlaps idx. numpy's dp[idx] += dp[idx-1]... Actually we need to be careful: we must use old dp values. Use temp = dp[idx].copy() then dp[idx+1] += temp. Fancy indexing dp[idx] creates a copy already, so dp[idx+1] += dp[idx] is safe: it reads dp[idx] (copy), then adds to dp[idx+1] (with duplicates handled by adding all — for duplicate target indices, numpy += with fancy indexing... "a[idx] += b" with duplicate idx is undefined-ish but here idx+1 has duplicates only if idx has duplicates, which it doesn't since positions are distinct). Wait idx are distinct positions j-1, so idx+1 distinct. Good. And dp[idx] creates a copy first, then dp[idx+1] += copy works correctly.

So per element of A: we do a gather of size c_a (number of occurrences of a in B) and scatter. Total work sum over a of c_a = M per... no. For each a in A, cost is O(|occ(a in B)|). Total cost = sum over A elements of occurrences of that value in B ≤ N * max occurrences. Worst case: A all same value, B all same value: then cost = N * M = 4e10. Still too slow. Hmm, but with capping at 2, once dp entries are saturated... Let's think: if B is all same value x and A is all x with n of them, count = C(n,m) ≥ 2 immediately when n ≥ m and not exactly... n ≥ m: if n == m, count = 1; if n > m, count ≥ 2 → Yes. So we can handle quickly? But general algorithm with numpy still slow.

Alternative known trick: cap at 2, and note that if dp[j] ≥ 1 and dp[j-1] ≥ 1 ... hmm.

Let me search memory: This problem is AtCoder ABC "236 E"? No. Hmm, "There is a sequence A... determine whether there are at least two subsequences matching B" — I think it's from AtCoder Beginner Contest 233? Hmm.

Actually I think the intended solution is O(N*M) DP with capping? No — constraints N ≤ 2e5 and M ≤ N. Hmm, but maybe there's a neat trick: If the answer count ≥ 2, then... Let's think about the structure.

Observation: Consider the greedy leftmost matching: positions l_1 < l_2 < ... < l_M (positions of B greedily matched earliest). If B is not a subsequence, answer No. Otherwise, the number of ways ≥ 2 iff there exists k such that we can use a position different from l_k for B_k. Hmm, more precisely:

Claim: cnt ≥ 2 iff there exists an index k (1 ≤ k ≤ M) and a position p with A[p] = B[k], such that (i) prefix B_1..B_{k-1} can be matched in A[1..p-1]... Actually let's think about it as: total count = sum over matchings. Let's define for each k: L_k = greedy leftmost position for B_k (min possible position for B_k such that B_1..B_k match with B_k at L_k), R_k = greedy rightmost position (max possible position for B_k such that B_k..B_M match). Then a position p can be the position of B_k in some matching iff L_k ≤ p ≤ R_k.

cnt[M] ≥ 2 iff there exist two different matchings. Two different matchings differ. Suppose matchings M1 ≠ M2. Then there's some k where positions differ, say p_k in M1, q_k in M2, p_k < q_k WLOG (choose first differing k; then before k they coincide, so p_k < q_k). Then in particular, matching M1 exists with B_k at position p_k where p_k < q_k ≤ R_k... 

Hmm, alternative: Let's think of the condition: cnt ≥ 2 iff there exists k and p with A[p] = B[k], L_k ≤ p ≤ R_k, and p is "usable" — i.e., the matchings can be arranged. Hmm. Actually I recall the standard result: the number of ways ≥ 2 iff there exists an index k such that we can "shift": Let's think about the DP with capping — it's simple and correct. The issue is only performance.

Let's think about performance more cleverly. Since we only need to know if count ≥ 2, cap dp at 2. dp is a non-decreasing... hmm.

Key insight for fast solution: Consider processing A and maintaining dp[0..M] with values in {0,1,2}. There's a classic trick: if dp[j] and dp[j+1]... hmm.

Alternative approach: think of it as the "count ≥ 2" condition can be checked with prefix/suffix reachability:

Define pre[k] = True if B_1..B_k can be matched as subsequence of A (prefix of A). Define suf[k] = True if B_k..B_M can be matched in suffix of A starting from some position.

Standard: Let L_k = leftmost greedy position of B_k in A (with B_1..B_k matched using A[1..l_k]). Let R_k = rightmost greedy position of B_k (B_k..B_M matched using A[r_k..A_n]).

Claim: cnt ≥ 2 iff there exists k in [1..M] and p, q with L_k ≤ p < q ≤ R_k, A[p] = A[q] = B_k, and additionally the prefix/suffix conditions hold: specifically, prefix B_1..B_{k-1} matchable in A[1..p-1]? Hmm not exactly, because we need the rest to match too.

Let's think again with a cleaner characterization. Let's define:

f(k, p) = True if B_1..B_k can be matched with B_k at position p (i.e., B_1..B_{k-1} matched in A[1..p-1] and A[p] = B_k).
g(k, p) = True if B_k..B_M can be matched with B_k at position p (B_k at p, rest after p).

f(k,p) holds iff A[p]=B_k and L_{k-1} < p... Actually f(k,p) iff A[p] = B_k and p ≥ L_k (where L_k is leftmost position for B_k). Hmm, is that right? If A[p] = B_k and we can match B_1..B_{k-1} in A[1..p-1]. The minimal p such that this holds is exactly L_k. But is it monotone: if p works and p' > p with A[p'] = B_k, does p' work? Yes: same matching of B_1..B_{k-1} fits in A[1..p-1] ⊆ A[1..p'-1]. So f(k,p) iff A[p]=B_k and p ≥ L_k (given L_k exists). Similarly g(k,p) iff A[p]=B_k and p ≤ R_k.

So a position p is usable for B_k iff L_k ≤ p ≤ R_k and A[p] = B_k.

Now, when is cnt ≥ 2? cnt = sum over matchings. Hmm, cnt ≥ 2 iff there exist two distinct valid matchings. 

Claim: cnt ≥ 2 iff there exist k and p < q with A[p] = A[q] = B_k, f(k,p) and g(k,q)... hmm no. Let's think: Suppose matchings M1 = (p_1<...<p_M), M2 = (q_1<...<q_M), distinct. Let k = first index where they differ, p_k < q_k. Then p_1..p_{k-1} = q_1..q_{k-1}, so f(k-1, p_{k-1}) holds and thus f(k, p_k) holds, and p_k ≥ L_k. Also q_k ≤ R_k since B_k..B_M matched in M2 from position q_k. So we have p_k < q_k both usable for B_k. Conversely, if we have p < q both usable for B_k with A[p]=A[q]=B_k: take a matching achieving L_k for the prefix up to k (using position p... wait p ≥ L_k so we can use a matching with B_k at p: B_1..B_{k-1} matched in A[1..p-1]). Then for the suffix, use q: B_{k+1}..B_M matched after q. Since p < q, these are compatible: positions from prefix matching are < p < q and suffix positions > q. So we get a matching with B_k at p. Similarly, matching with B_k at q. These two matchings are distinct (differ at position k). Hence cnt ≥ 2.

So: cnt ≥ 2 iff there exists k such that at least two positions p in [L_k, R_k] with A[p] = B_k... wait, no: we need two usable positions p<q for the same k. But careful: is having two positions p<q with A[p]=A[q]=B_k, both in [L_k, R_k] enough? Yes as shown. And necessary as shown. But wait: the necessary condition derived was p_k and q_k both in [L_k, R_k] with A = B_k, both usable. So condition: exists k such that #{p : L_k ≤ p ≤ R_k, A[p] = B_k} ≥ 2.

Hmm wait, but that's a strange condition — let's verify with samples.

Sample 1: A = 1 2 1 2, B = 1 2. L_1 = 1 (A[1]=1), R_1: rightmost greedy for B_1=1 such that 1,2 matched after: positions of 1 are 1,3; R_1 = 3 (since after 3 there's a 2 at position 4). So for k=1: positions p with A[p]=1, 1≤p≤3: positions 1 and 3 → two positions → Yes. ✓.

Sample 2: A = 1 2 1, B = 1 2. L_1 = 1, R_1 = 3 (rightmost 1 such that 2 follows: position 1 has 2 at position 2; position 3 has nothing after → R_1 = 1). Let me compute R properly: R_k = the maximum p such that B_k..B_M matched in A[p..N] with B_k at p. For k=1, B=1,2: rightmost greedy: match from the right: find 2 last at position 2, then find 1 before that: position 1. So R_1 = 1. For k=2, B_2=2: R_2 = 2, L_2 = 2 (2 at position 2, after matching 1 at 1). So k=1: positions with A=1 in [1,1]: only 1. k=2: positions with A=2 in [2,2]: only 1. So answer No. ✓

Sample 3: A = 1 1 2, B = 2 1. B not subsequence → No. ✓ (L_1 doesn't exist.)

Great, so the characterization: cnt ≥ 2 iff exists k with at least 2 positions p in [L_k, R_k] with A[p] = B_k. But note: if L_k doesn't exist (B not a subsequence) → No.

But wait, this condition needs L_k and R_k computed and then counting positions of value B_k in a range — that's easy with per-value sorted position lists and binary search. Total O((N+M) log N). 

But hold on — is the condition correct? Let me double check with a potential tricky example. A = 1 2 1 2, B = 1 2, we found 3 matchings. Condition gives Yes. ✓.

Another test: A = 2 1 1 2, B = 1 2? Matchings: B=1,2: (1 at pos2, 2 at pos4), (1 at pos 3, 2 at pos 4) → 2 matchings → Yes. Compute: L_1 = 2 (first 1), R_1: rightmost 1 with a 2 after: 1 at pos 3, then 2 at pos 4 → R_1 = 3. Positions of 1 in [2,3]: positions 2,3 → 2 positions → Yes ✓.

Another: A = 1 1, B = 1 1: L_1 = 1, R_1 = 2 (rightmost 1 such that another 1 after: position 2? need 1 at p and 1 after p; p=1 works with second 1 at 2; p=2 doesn't work since nothing after). So R_1 = 1, R_2 = 2, L_1 = 1, L_2 = 2. k=1: positions of 1 in [1,1] → 1. k=2: positions of 1 in [2,2] → 1. So No — correct, only one matching (1,2). ✓

Another tricky: A = 1 1 1, B = 1 1: L_1=1, L_2=2, R_1=2, R_2=3. k=1: positions of 1 in [1,2]: 1,2 → Yes ✓ (3 matchings).

Hmm, but consider a case where the two-position condition holds for k but... it seems solid. Actually wait, there's a subtlety: the condition "two positions p<q with A[p]=A[q]=B_k, p ≥ L_k, q ≤ R_k". We showed sufficiency directly. Necessity: from two distinct matchings, first differing index k gives p_k ≥ L_k (since p_k is a valid position for B_k with prefix matchable) and q_k ≤ R_k. Both A[p_k]=A[q_k]=B_k and p_k<q_k. Yes.

Hmm, but actually simpler: cnt ≥ 2 iff exists k such that count of positions of B_k in [L_k, R_k] ≥ 2. Equivalently: exists k such that the set of positions usable for B_k has size ≥ 2.

Alternatively, a simpler equivalent formulation: the number of ways ≥ 2 iff ... whatever, we have a characterization.

Hmm, but wait. Let me reconsider: is it even simpler? The condition is: exists k such that A has ≥2 occurrences of B_k within [L_k, R_k]. Note L_1 ≤ ... and R_1 ≥ ... Let me just double check with a case: A = 1 2 2 1, B = 2 1. Matchings: 2 at pos1, 1 at pos4; 2 at pos2, 1 at pos4 → 2 matchings. Compute: L_1 (for B_1=2) = 1. R_1: rightmost 2 with a 1 after: pos 2 (2 at pos 2, then 1 at pos 4) → R_1 = 2. Positions of 2 in [1,2]: pos1, pos2 → 2 → Yes ✓. L_2 = 2 (first 1 after a 2: pos 4? positions of 1: 1 and 4; need 1 after a 2 → pos 4). R_2 = 4. Positions of 1 in [2,4]: pos 4 only → 1. So Yes from k=1. ✓

Great. Now implement:

1. Read N, M, A list, B list.
2. Compute L_k for k=1..M: iterate A, pointer j=0; for each a in A: if j < M and a == B[j]: L[j] = index (0-based) i, j += 1. If j < M at end → No.
3. Compute R_k: iterate A backwards, pointer j=M-1; for i from N-1 downto 0: if j >= 0 and A[i] == B[j]: R[j] = i, j -= 1. (R[M-1] is the last occurrence of B[M-1].)
4. For each value v, list of positions (sorted) — build dict from value → list of indices in A.
5. For each k: count positions of B_k in [L_k, R_k] using bisect; if ≥ 2 → Yes.

Wait, but do we need L_k ≤ R_k? If B is a subsequence then L_k ≤ R_k always (since greedy leftmost match position ≤ rightmost match position). Yes, standard.

Complexity: O((N + M) log N). Good.

Alternatively simpler: use numpy for speed. Let's just write plain Python with bisect — N, M up to 2e5, fine.

Actually, even simpler approach: instead of per-value lists, note that we need count of positions of B_k in range. Use dict value → sorted list (built by iterating in order, so already sorted).

Let me write:

```python
import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]
    B = data[2+n:2+n+m]
    # compare as bytes to avoid int conversion? A_i up to 1e9, no leading zeros presumably, so bytes comparison works but safer to convert to int.
    A = list(map(int, A))
    B = list(map(int, B))
    L = [0]*m
    j = 0
    for i in range(n):
        if j < m and A[i] == B[j]:
            L[j] = i
            j += 1
            if j == m:
                break
    if j < m:
        print("No")
        return
    R = [0]*m
    j = m-1
    for i in range(n-1, -1, -1):
        if j >= 0 and A[i] == B[j]:
            R[j] = i
            j -= 1
    # positions
    pos = {}
    for i, v in enumerate(A):
        pos.setdefault(v, []).append(i)
    for k in range(m):
        v = B[k]
        lst = pos[v]
        lo = bisect_left(lst, L[k])
        hi = bisect_left(lst, R[k]+1)  # count of positions < = R[k]
        if hi - lo >= 2:
            print("Yes")
            return
    print("No")

main()
```

Careful: after break in the L loop, R computation: if B isn't a subsequence we already returned. Fine.

Note: the break in L loop leaves L partially filled, but we return. Good.

Let me double-check the correctness of the characterization once more with a subtle example. Consider A = [1, 2, 1], B = [1, 1]. L_1 = 0, L_2 = 2. R_2 = 2, R_1 = 0 (rightmost 1 with another 1 after: 1 at pos 0 with second 1 at pos 2 → R_1 = 0). k=1: positions of 1 in [0,0]: 1 → count 1. k=2: positions of 1 in [2,2]: 1 → count 1. Answer No. Indeed only one matching: (pos1, pos3) → 1 way ✓.

Another: A = [1, 3, 1], B = [1, 1]: same → No. But matchings: 1 at pos1, 1 at pos3 → only 1 way ✓.

Another interesting case: A = [1,1,1], B = [1,1] → Yes, count = 3 ✓.

Now a case where dp says 2 but characterization... let's think of A = [1,2,1,2], B=[1,1,2]? B not subsequence (only two 1s: 1 at pos1, pos3; then 2 after pos3: pos4 → yes it is a subsequence: 1,1,2 = positions 1,3,4 → 1 way only). Compute: L_1=0, L_2=2, L_3=3. R_3=3, R_2=2 (rightmost 1 with a 2 after: 1 at pos 2 (0-based), 2 at pos 3 → R_2=2), R_1 = 0. k=1: positions of 1 in [0,0] → 1. k=2: positions of 1 in [2,2] → 1. k=3: positions of 2 in [3,3] → 1. Answer No ✓.

Good.

Let me also consider a case where a value appears twice in range but the count of matchings is exactly... Suppose A = [1,2,2,1], B = [1,2]. Matchings: 1@0 with 2@1, 1@0 with 2@2, 1@3? no 2 after. So 2 matchings → Yes. Compute: L_1 = 0, R_1 = 3 (rightmost 1 with 2 after? 1 at pos 3 has no 2 after → R_1 = 0). Positions of 1 in [0,0] → 1. k=2: B_2 = 2, L_2 = 1, R_2 = 2. positions of 2 in [1,2]: 1,2 → 2 → Yes ✓.

Great.

Now, hmm, but I want to double check the equivalence proof once more for necessity direction: we need L_k defined as minimum position p such that A[p]=B_k and B_1..B_{k-1} matchable in A[0..p-1]. Greedy leftmost matching gives this minimal position. Proof: if B_1..B_{k-1} matchable in A[0..p-1] then greedy leftmost match of B_1..B_{k-1} ends at position ≤ p-1, so greedy continues to find B_k at some position ≤ p... hmm, need greedy L_k ≤ p. Standard: greedy leftmost matching of B_1..B_k ends at minimal possible last position over all matchings. So if there's a matching with B_k at p, then greedy's end position L_k ≤ p. And greedy achieves a matching with B_k at L_k. So minimal usable p = L_k, and any p ≥ L_k with A[p]=B_k is usable (monotone). ✓

Similarly R_k = maximal position for B_k. ✓

Implementation performance: building pos dict for 2e5 elements, fine.

Let me also consider using bytes directly without int conversion for speed — not needed.

Edge: M could equal N; fine.

Let me finalize the code.

One more consideration: what if there are multiple test... no, single test.

Final code:

```python
import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))
    # leftmost greedy
    L = [-1]*m
    j = 0
    for i in range(n):
        if A[i] == B[j]:
            L[j] = i
            j += 1
            if j == m:
                break
    if j < m:
        sys.stdout.write("No\n")
        return
    R = [-1]*m
    j = m - 1
    for i in range(n-1, -1, -1):
        if A[i] == B[j]:
            R[j] = i
            j -= 1
            if j < 0:
                break
    pos = {}
    for i in range(n):
        v = A[i]
        if v in pos:
            pos[v].append(i)
        else:
            pos[v] = [i]
    for k in range(m):
        lst = pos[B[k]]
        lo = bisect_left(lst, L[k])
        hi = bisect_left(lst, R[k] + 1)
        if hi - lo > 1:
            sys.stdout.write("Yes\n")
            return
    sys.stdout.write("No\n")

main()
```

Wait, careful with the loop for L: `if A[i] == B[j]` — if j == m we break already, so j < m always when checked. Good.

For R: after j becomes -1 we break. Good.

I'm fairly confident. But let me also sanity-check the DP approach on a random small case mentally... Actually let me verify with a brute force reasoning on a slightly complex case.

A = [1, 2, 1, 2, 1], B = [1, 2, 1]. Count of matchings: choose positions for 1,2,1. Count = number of triples i<j<k with A_i=1, A_j=2, A_k=1. Positions of 1: 0,2,4; of 2: 1,3.
- j=1: i ∈{0}, k ∈ {2,4} → 2.
- j=3: i ∈ {0,2}, k = 4 → 2.
Total 4 → Yes.
Characterization: L_1=0, L_2=1, L_3=2. R: rightmost: B_3=1 → last 1 at 4 → R_3=4; B_2=2 → rightmost 2 with a 1 after: pos 3 (1 at 4) → R_2=3; B_1=1 → rightmost 1 with (2,1) after: 1 at 2, then 2 at 3, then 1 at 4 → R_1 = 2.
k=1: positions of 1 in [0,2]: 0,2 → 2 → Yes ✓.

Now a case where the answer is Yes but only via k>1 — e.g., A = [1, 2, 2, 1, 2], B = [1,2]. Matchings: 1@0 with 2@1,2@2,4 → 3; 1@3 with 2@4 → 1. Total 4 → Yes. Characterization: R_1 = 0 (1 at pos3 has no 2 after) → count of 1s in [0,0] = 1. k=2: L_2=1, R_2=4. positions of 2 in [1,4]: 1,2,4 → 3 ≥ 2 → Yes ✓.

Good.

I'll go with this.

Alternatively, to be extra safe, I could implement the DP with capping using a smarter method, but the characterization proof is solid.

Hmm, let me reconsider once more whether the condition "exists k with ≥2 usable positions for B_k" is truly equivalent. Potential issue: what if p and q both usable for B_k but p... yes we constructed two distinct matchings. Both valid. Distinct since they differ at index k (positions p vs q). ✓

Necessity: from two distinct matchings M1 ≠ M2, find first differing index k. p_k < q_k (since prefix positions equal, and both strictly increasing). p_k usable (A[p_k]=B_k and B_1..B_{k-1} matched in A before p_k → p_k ≥ L_k; also p_k ≤ R_k automatically since a full matching exists through p_k). q_k ≥ L_k and ≤ R_k. So two usable positions. ✓

Great. Final answer.
</thinking>

## Approach

**Key characterization.** For each `k`, let
- `L[k]` = smallest position where `B_k` can sit in some matching (greedy leftmost matching of `B_1..B_k`),
- `R[k]` = largest position where `B_k` can sit (greedy rightmost matching of `B_k..B_M`).

Then a position `p` is *usable* for `B_k` iff `A[p] = B_k` and `L[k] ≤ p ≤ R[k]` (monotonicity: if `p ≥ L[k]` works, so does any later occurrence of `B_k`, since the prefix matching still fits before it).

**Claim:** the number of matching subsequences is ≥ 2 ⟺ there is some `k` with at least two usable positions for `B_k`.

*Proof sketch.*
(⇐) Take a matching with `B_k` at `p` (prefix greedily leftmost, fits before `p`) and another with `B_k` at `q > p` (suffix greedily rightmost, starts after `q`); they are valid and differ at index `k`.
(⇒) If two matchings differ, let `k` be the first differing index; their positions `p_k < q_k` are both valid positions for `B_k`, hence both lie in `[L[k], R[k]]`.

So: build, for each value, its sorted list of indices in `A`; if `B` isn't a subsequence → `No`; otherwise for each `k` count occurrences of `B_k` in `[L[k], R[k]]` with binary search. Total `O((N+M) log N)`.

Verified against all samples (e.g. sample 1: `L[1]=0, R[1]=2` (0-based) gives two `1`s in range → Yes; samples 2 & 3 give No).

```python
import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))

    # leftmost greedy matching positions for B_1..B_M
    L = [-1] * m
    j = 0
    for i in range(n):
        if A[i] == B[j]:
            L[j] = i
            j += 1
            if j == m:
                break
    if j < m:
        sys.stdout.write("No\n")
        return

    # rightmost greedy matching positions
    R = [-1] * m
    j = m - 1
    for i in range(n - 1, -1, -1):
        if A[i] == B[j]:
            R[j] = i
            j -= 1
            if j < 0:
                break

    # sorted index lists per value
    pos = {}
    for i in range(n):
        v = A[i]
        lst = pos.get(v)
        if lst is None:
            pos[v] = [i]
        else:
            lst.append(i)

    for k in range(m):
        lst = pos[B[k]]
        lo = bisect_left(lst, L[k])
        hi = bisect_left(lst, R[k] + 1)
        if hi - lo > 1:
            sys.stdout.write("Yes\n")
            return

    sys.stdout.write("No\n")

main()
```