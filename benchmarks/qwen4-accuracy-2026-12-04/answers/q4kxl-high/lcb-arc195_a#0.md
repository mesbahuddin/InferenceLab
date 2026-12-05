<thinking>
We need to count whether there are at least 2 subsequences matching B. Standard approach: DP with counting capped at 2, or greedy: for each position, compute the DP counting number of ways mod nothing, capped at 2. N up to 2e5, M up to 2e5, so DP would be O(N*M) = 4e10 — too slow. Need a faster approach.

Standard approach: compute for each index i in A, the largest j such that A[i] can be the j-th element... Actually a common technique: dp[j] = number of ways to match prefix B_1..B_j using processed prefix of A, capped at 2. For each element a in A, we iterate... still O(N*M) worst case.

Alternative approach: Let f(i) = the maximum index j such that A[i..] ... Hmm.

Better approach: Use the "next occurrence" DP. Let's define: for each position i in B (1..M), we want to greedily count ways.

Standard technique: define cnt[j] = number of ways to form B_1..B_j as subsequence of A. We want to know if cnt[M] >= 2. Use the recurrence cnt[j] = sum over positions p with A[p]=B_j of (ways to form B_1..B_{j-1} using A[1..p-1]).

Key: ways to form B_1..B_{j-1} using A[1..p-1] — this is a prefix count. Hmm.

Alternative known trick: This is AtCoder ABC ... "Two Sequences"? Let me think: I recall a problem where the answer is computed by considering: there are at least two subsequences iff there exists a position where you can choose two different last-element positions... Actually the condition: two distinct subsequences (as sets of positions) match B. Two position-sets differ; let the largest differing position... Hmm, think: if two distinct index tuples (p_1<...<p_M) and (q_1<...<q_M) with A[p_k]=B_k, A[q_k]=B_k. They first differ at some index k: p_k != q_k, say p_k < q_k, and p_i = q_i for i<k. Then p_1..p_{k-1} fixed... Actually the simplest way: the two tuples differ; consider the first index where they differ, or the last. Let's think of a simpler characterization: there are ≥2 subsequences iff there exist positions i < j in A with A[i] = A[j] and B_t such that ... hmm.

Consider a canonical construction: the greedy leftmost matching. If the greedy leftmost match works, then there's more than one match iff there exists an alternative. Hmm, let's think about counting with a different method.

Approach: compute suffix DP: let g[j] = the minimal starting index s such that B_1..B_j is a subsequence of A[s..N]. This can be computed in O(N) or O(N log N) with next-occurrence tables? Computing g[M], g[M-1], ... g[1]: g[j] = min index s such that B_j appears at position ≥ ... Hmm: g[1] = min position of B_1. g[j] = min over positions p ≥ g[j-1] with A[p]=B_j of (min position p' ≥ g[j] with A[p']=B_{j-1})... This requires 2D queries.

Actually simpler: define for each j, the set of possible starting positions forms an interval? g[j] is the minimal start such that B_1..B_j is a subsequence of A[g[j]..N]. Yes, that's monotone: if B_1..B_j is subsequence of A[s..], then it's subsequence of A[s'..] for s' ≤ s. And g[j] is well-defined minimal. g is computed as: g[M] = minimal start; then g[j-1] = minimal start s such that exists p ≥ s with A[p]=B_{j-1} and B_1..B_{j-2} subsequence of A[p+1..], i.e., p ≥ ... wait careful: g[j-1] needs B_1..B_{j-1} in A[s..]. Hmm, we go from j-1 to j: g[j] = min over p ≥ s with A[p] = B_j, such that B_1..B_{j-1} subsequence of A[s..p-1]. So p must satisfy p-1 ≥ g[j-1], i.e., p ≥ g[j-1]+1. So g[j] = min position p ≥ g[j-1]+1 with A[p] = B_j. That's O(N) using next occurrence table. Good, so feasibility check is easy.

But counting ≥ 2 needs counting.

Counting approach with cap 2: Standard trick — process A left to right, maintain dp[j] capped at 2 for j from high to low. That's O(N*M).

Better: Think of counting the number of matches. Since we only care whether ≥2, we can think: number of matches ≥ 2 iff ... Let's think about the structure. Let L = leftmost greedy matching positions (p_1 < p_2 < ... < p_M) using greedy earliest. Let R = rightmost greedy matching (q_1 > q_2 > ... ) matching from the end. Hmm.

If there are two distinct matches, then... Let me think about a counting via "for each pair (i, j) of adjacent matched positions" approach.

Alternative approach: Count using the formula: total count = sum over choices of position for the "second-to-last" element? Hmm.

Let's think: count = number of tuples. Consider the last element B_M: count = sum over p with A[p]=B_M of c(M-1, p-1) where c(k, p) = number of ways to match B_1..B_k in A[1..p]. Hmm, 2D.

Another known approach: Use divide and conquer / "counting subsequences ≥2" characterization:

Claim: There are at least two matches iff there exist indices i<j in B... Hmm, let me think about it differently.

Think: two distinct matches P and Q. Consider the "canonical" leftmost match P (greedy earliest). If P != Q, then there is a first index k where they differ, and P_k < Q_k, with P_i = Q_i for i<k. Then A[P_k..Q_k - 1] contains B_k at position... hmm, actually we know P_{k} < Q_k, and A[P_k] = A[Q_k] = B_k. And B_1..B_{k-1} matched at P_1..P_{k-1} = Q_1..Q_{k-1}, so Q_k > P_{k-1}. So: there exists k such that A[P_k] = B_k, and there's another occurrence of B_k in A[P_k+1 .. Q_k-1]? Actually we just need: for some k, the count of positions p with A[p]=B_k and p ≥ P_{k-1}+1... hmm, more precisely, need two different values for the k-th position while keeping prefix and suffix matchable.

Let's think in terms of: matches ≥ 2 iff exists k and two positions p < q with A[p]=A[q]=B_k, such that B_1..B_{k-1} is a subsequence of A[1..p-1] and B_{k+1}..B_M is a subsequence of A[q+1..N]. Then two matches exist (with same prefix and suffix, different k-th). Conversely if two matches differ, taking the first differing index k... wait, but the prefix positions might differ earlier? No: first differing index means P_i = Q_i for i < k. So the prefix positions P_1..P_{k-1} match B_1..B_{k-1} in A[1..P_{k-1}-1], and suffix Q_{k+1}..Q_M match B_{k+1..M} in A[Q_k+1..N]. So yes, condition is equivalent.

So condition: exists k, and positions p < q with A[p]=A[q]=B_k, P_{k-1}+1 ≤ p (where P_0 = 0 meaning p ≥ 1), and q ≤ S_{k+1}-1 where S_{k+1} = smallest start index such that B_{k+1}..B_M is a subsequence of A[S_{k+1}..N], with S_{M+1} = N+1.

Define pref[k] = minimal p such that B_1..B_k is a subsequence of A[1..p] (greedy leftmost). That's the greedy leftmost matching: P_k = pref[k].

Define suf[k] = maximal q such that B_k..B_M is a subsequence of A[q..N] (greedy rightmost). That's S_{k} - 1 where computed as above.

Then condition: exists k such that there are at least two positions p<q in A with A[p]=A[q]=B_k, pref[k-1] < p and q < suf[k+1] (i.e., q ≤ suf[k+1], using suf defined as max index). Let's define L_k = pref[k] (leftmost match end position for prefix of length k) and R_k = the rightmost position where B_k..B_M can start (i.e., max q with B_k..B_M subsequence of A[q..N]). For the condition with element k: need p ≥ pref[k-1]+1 and q ≤ suf[k+1]-1 where suf[k+1] = max position such that B_{k+1}..B_M subsequence of A[suf[k+1]..N]; with suf[M+1] = N+1. So q ≤ N and q ≤ suf[M+1]-1 = N when k=M.

So: count occurrences of value B_k in A within range [pref[k-1]+1, suf[k+1]-1]; if ≥ 2 then Yes.

Wait, but careful: is this correct? We need p<q both in that range with A[p]=A[q]=B_k. Yes, count of B_k in that range ≥ 2.

But hold on — is that condition sufficient and necessary? Necessary: shown above. Sufficient: if such p,q exist, then prefix B_1..B_{k-1} matched at pref positions (all < p) and suffix B_{k+1}..B_M matched at suf[k+1] positions (all > q ≥ ... well > q since suf positions start at suf[k+1] > q). So two distinct tuples. Yes.

Now compute pref[k] and suf[k]:
- pref[0] = 0; pref[k] = next occurrence of B_k at position ≥ pref[k-1]+1. If none, answer No (0 matches).
- suf[M+1] = N+1; suf[k] = prev occurrence of B_k at position ≤ suf[k+1]-1. If none, No.

Then for each k from 1 to M: range [pref[k-1]+1, suf[k+1]-1], count occurrences of B_k in that range using prefix counts per value. If count ≥ 2 → Yes.

Complexity O(N + M) with a dict of sorted lists and binary search (bisect), plus next/prev occurrence arrays.

Computing pref[k]: need next occurrence of B_k at position ≥ pref[k-1]+1. Using dict value -> sorted list of positions, bisect. O(M log N). Fine.

Let me double check with sample 3: A = 1 1 2, B = 2 1. pref[0]=0, pref[1] = first occurrence of 2 = 3. pref[2]: next occurrence of 1 after position 3 → none → No. Correct.

Sample 1: A = 1 2 1 2, B = 1 2. positions of 1: [1,3], 2: [2,4]. pref[1]=1, pref[2]=2. suf[3]=N+1=5, suf[2] = last occurrence of 2 at ≤ 4 = 4. suf[1] = last occurrence of 1 at ≤ 3 = 3.
k=1: range [pref[0]+1, suf[2]-1] = [1, 3]. occurrences of B_1=1 in [1,3]: positions 1,3 → count 2 ≥2 → Yes. Correct.

Sample 2: A=1 2 1, B=1 2. positions 1:[1,3], 2:[2,2]. pref[1]=1, pref[2]=2. suf[3]=4, suf[2]=2, suf[1]= last 1 at ≤1 = 1.
k=1: range [1, suf[2]-1] = [1,1]: count of 1 = 1 <2. k=2: range [pref[1]+1, suf[3]-1] = [2,3]: occurrences of 2 → just position 2 → count 1 <2. → No. Correct.

Great.

Edge: also need feasibility: if pref[M] doesn't exist → 0 matches → No.

Implementation:

```python
import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]
    B = data[2+n:2+n+m]
    # use ints
    from collections import defaultdict
    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i)  # 0-indexed
    # convert to ints for keys? bytes keys are fine as they are hashable and consistent.
```

Using bytes as keys is fine (b'1' == b'1'). Just make sure to use them consistently. That avoids int conversion cost. Actually converting to int is O(N) and fine too. Bytes are already there, using them as dict keys works.

Compute pref:
pref = [0]*(m+1) with pref[0] = 0 (0-indexed positions: let's use 0-indexed consistently).

Let's use 0-indexed: A[0..n-1], B[0..m-1]. pref[0] = 0 means prefix of length 0 uses nothing, next search starts at index 0. pref[k] = index of the matched position of B[k-1]. Define prefStart[k] = pref[k-1]+1.

For k in 0..m-1 (0-indexed): lst = pos[B[k]]; idx = bisect_left(lst, pref[k]) where pref[k] is the start search index. If idx == len(lst): print No. else pref[k+1] = lst[idx].

Store pref array: P[k] for k in 0..m: P[0] = 0 (start search index for first element), P[k+1] = matched index of B[k]. Then search start for element k is P[k].

Similarly suffix: S[m] = n (search start going backwards: prev occurrence at index ≤ S[k]-1). Let S[m] = n meaning "max allowed index for element m is n-1". Compute: for k from m-1 down to 0: lst = pos[B[k]]; j = bisect_right(lst, S[k]-1) - 1; if j < 0 → No; else S[k] = lst[j].

Then for each k: lo = P[k] + 1 (positions p > matched index of B[k-1]; for k=0, lo = 0? P[0] = 0, so lo = P[0]... hmm. For k=0, condition is p ≥ 0, i.e., lo = P[0] = 0. Wait: P[k] as defined = search start = pref[k-1]+1 in 1-indexed. Let me recompute: In 1-indexed, pref[k-1] = matched index of B_{k-1} (0 if k=1). Condition p ≥ pref[k-1]+1. So lo = (matched index of B_{k-1}) + 1 = search start for element k = P[k] in 0-indexed terms? Let's define P in 0-indexed: for k, lo_k = matched index of B[k-1] in 0-indexed + 1, and for k=0, lo_0 = 0. So define array prevIdx[k] = matched index of B[k] (-1 for k=-1). lo_k = prevIdx[k-1] + 1.

And hi_k = (matched index of suffix start for B[k+1]) - 1 = S[k+1] - 1 where S[m] = n (so hi = n-1 for k = m-1). In 0-indexed: S[k] = max index q such that B[k..m-1] is subsequence of A[q..n-1]; S[m] = n (empty suffix, q can be n meaning positions from n onwards - but for hi we need q ≤ n-1 = S[m]-1 ✓).

So: for each k, count occurrences of B[k] in [prevIdx[k-1]+1, S[k+1]-1] where prevIdx[-1] = -1. Count ≥ 2 → Yes.

Use bisect: lst = pos[B[k]]; l = bisect_left(lst, lo); r = bisect_right(lst, hi); count = r - l.

Total O((N+M) log).

Also careful: M ≤ N guaranteed.

Let me write the code.

```python
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]
    B = data[2+n:2+n+m]
    pos = defaultdict(list)
    for i in range(n):
        pos[A[i]].append(i)
    # prefix matches
    prev = [-1]*m  # prev[k] = index where B[k] matched (leftmost greedy)
    start = 0
    ok = True
    for k in range(m):
        lst = pos.get(B[k])
        if not lst:
            ok = False
            break
        i = bisect_left(lst, start)
        if i == len(lst):
            ok = False
            break
        prev[k] = lst[i]
        start = lst[i] + 1
    if not ok:
        print("No")
        return
    # suffix matches
    nxt_max = n  # S[m]
    S = [n]*m  # S[k] = matched index (max) for B[k..]
    lim = n  # max allowed index+1
    for k in range(m-1, -1, -1):
        lst = pos[B[k]]
        j = bisect_right(lst, lim-1) - 1
        if j < 0:
            print("No")
            return
        S[k] = lst[j]
        lim = lst[j]
    # check
    for k in range(m):
        lst = pos[B[k]]
        lo = (prev[k-1] + 1) if k > 0 else 0
        hi = (S[k+1] - 1) if k < m-1 else n-1
        if hi >= lo:
            c = bisect_right(lst, hi) - bisect_left(lst, lo)
            if c >= 2:
                print("Yes")
                return
    print("No")

main()
```

Wait — careful with `lim = lst[j]` then next iteration uses lim-1 = lst[j]-1, meaning prev occurrence at index ≤ lst[j]-1. ✓.

For S[m] = n handled by using n-1 as max for k=m-1: hi for k=m-1 is n-1. ✓

Note: the suffix loop always succeeds if prefix succeeded? Not necessarily but doesn't matter; it's a safe check.

Hmm, one thing: default dict `pos.get(B[k])` — if key missing, returns None; but since B values might not be in A, that's handled.

Let me double-check the equivalence argument once more with a tricky case. A = [1,1], B = [1,1]. pref: prev[0]=0, prev[1]=1. S[1] = 1, S[0] = 0. k=0: lo=0, hi=S[1]-1=0 → range [0,0]: count of 1 in [0,0] = 1 <2. k=1: lo = prev[0]+1 = 1, hi = n-1 = 1 → count 1 <2. Output No. Correct — only one way.

A = [1,1,1], B=[1]: prev[0]=0, S[0]=2. k=0: lo=0, hi=2 → count 3 ≥2 → Yes. Correct.

A=[1,2,1,2,1], B=[1,2,1]: prev: [0,1,2]. S: S[2]=2, S[1]= last 2 at ≤ ... let's compute: lim=5, k=2: lst of 1 = [0,2,4], bisect_right(lst,4)-1 = 3 → S[2]=4, lim=4. k=1: lst 2 = [1,3]; bisect_right(lst, 3)-1 = 1 → S[1]=3, lim=3. k=0: lst 1 = [0,2,4]; bisect_right(lst,2)-1 = 1 → S[0]=2.
Check k=0: lo=0, hi=S[1]-1=2 → occurrences of 1 in [0,2]: 0,2 → 2 ≥ 2 → Yes. Correct? Let's verify: matches of (1,2,1) in [1,2,1,2,1]: positions (0,1,2), (0,1,4), (0,3,4), (2,3,4) → 4 matches. Yes.

Another test: A = [1,2,2], B=[2]. prev[0]=0, S[0]=2. lo=0, hi=2 → occurrences of 2: 1,2 → 2 → Yes. Correct.

Another: A = [1,2,1], B = [1,2,1]. Only match (0,1,2) → No. prev: 0 → 0 (pos of 1 first is 0), then 2 at ≥1 → 1, then 1 at ≥2 → 2. S: lim=3: k=2: lst1=[0,2], bisect_right(lst,2)-1=1 → S[2]=2, lim=2. k=1: lst2=[1], bisect_right(lst,1)-1=0 → S[1]=1, lim=1. k=0: lst1=[0,2], bisect_right(lst,0)-1 = 0 → S[0]=0.
Check k=0: lo=0, hi=S[1]-1=0 → count of 1 in [0,0] = 1. k=1: lo=prev[0]+1=1, hi=S[2]-1=1 → count of 2 in [1,1] = 1. k=2: lo=prev[1]+1=2, hi=n-1=2 → count of 1 in [2,2] = 1. → No. Correct.

Now, performance: reading 2e5 numbers, fine.

One more consideration: using bytes objects as dict keys — data tokens are bytes. A[i] and B[j] as bytes: e.g., b'007' vs b'7' wouldn't be equal, but input integers have canonical representation presumably. Risky? Constraints say values up to 1e9, standard input would use canonical form. But leading zeros or '+' signs are unlikely. To be safe, convert to int. Converting 4e5 tokens to int is fast enough (maybe 0.1-0.2s). Let's convert.

Actually, we can convert with a map: A = list(map(int, data[2:2+n])) etc. Fine.

Let me finalize code.

Potential recursion/performance issues: none.

Edge case: n = m, etc.

Write final code.
</thinking>

## Approach

Two distinct matches (as position tuples) `P` and `Q` exist iff there is some index `k` and two positions `p < q` with `A[p] = A[q] = B_k`, such that:
- `B_1..B_{k-1}` is a subsequence of `A[1..p-1]`, and
- `B_{k+1}..B_M` is a subsequence of `A[q+1..N]`.

(Reason: take the first index where the two tuples differ — the common prefix uses positions before `p`, the common suffix after `q`. Conversely such `p,q` immediately build two different tuples.)

So let:
- `prev[k]` = greedy leftmost matching index of `B_k` (prefix greedy),
- `S[k]` = greedy rightmost start index such that `B_k..B_M` fits in `A[S[k]..]` (suffix greedy).

Then for each `k` we just need to count occurrences of value `B_k` inside the range `[prev[k-1]+1, S[k+1]-1]`; if that count is ≥ 2 → **Yes**.

Greedy arrays are computed with a dictionary of sorted position lists + binary search (`bisect`), giving O((N+M) log N) total.

```python
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    pos = defaultdict(list)
    for i in range(n):
        pos[A[i]].append(i)

    # prefix greedy: prev[k] = leftmost index matching B[k]
    prev = [-1] * m
    start = 0
    for k in range(m):
        lst = pos.get(B[k])
        if not lst:
            print("No")
            return
        i = bisect_left(lst, start)
        if i == len(lst):
            print("No")
            return
        prev[k] = lst[i]
        start = lst[i] + 1

    # suffix greedy: S[k] = rightmost index such that B[k..m-1] fits in A[S[k]..]
    S = [n] * m
    lim = n  # max allowed index + 1
    for k in range(m - 1, -1, -1):
        lst = pos[B[k]]
        j = bisect_right(lst, lim - 1) - 1
        if j < 0:
            print("No")
            return
        S[k] = lst[j]
        lim = lst[j]

    # check each position k
    for k in range(m):
        lst = pos[B[k]]
        lo = (prev[k - 1] + 1) if k > 0 else 0
        hi = (S[k + 1] - 1) if k < m - 1 else n - 1
        if hi >= lo:
            c = bisect_right(lst, hi) - bisect_left(lst, lo)
            if c >= 2:
                print("Yes")
                return
    print("No")

main()
```