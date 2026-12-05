<thinking>
We need to count whether number of subsequences matching B is at least 2. Standard DP: dp[j] = number of ways to match first j elements of B using prefix of A. dp[0]=1, for each a in A: for j from m down to 1: if B[j]==a: dp[j]+=dp[j-1]. Then check dp[m]>=2. Need to cap at 2 to avoid big numbers (but Python big ints fine, though could be huge — better cap at 2). Use early exit: if dp[m] >= 2 output Yes.

Complexity O(N*M) worst case = 2e5 * 2e5 = too much. Need faster.

Hmm. N up to 2e5, M up to 2e5. O(N*M) is 4e10, too slow.

Better approach: greedy from the right. The number of ways is at least 2 iff ... Standard approach: find the leftmost greedy matching, and rightmost greedy matching. If leftmost greedy match position for last element != rightmost greedy match, then there are at least 2? Let's think.

Actually, the count is at least 2 iff there exist two distinct matchings. Equivalent: there exists an index i such that we can shift... Hmm.

Let's think: Let L[k] = the earliest index (1-based) where B[k] can be matched greedily using prefix (i.e., L[1] = first occurrence of B[1], L[k] = smallest index > L[k-1] with A[index]==B[k]). Let R[k] = latest index: R[m] = last occurrence of B[m], R[k] = largest index < R[k+1] with A[index]==B[k].

A matching exists iff L is fully defined. The number of matchings is >= 2 iff ... The total count equals number of tuples. Hmm, a known result: the number of matchings is at least 2 iff there exists some k where the greedy left and right differ, i.e., L[m] != R[m]? Actually if the greedy matching is unique... Let's think more carefully.

Claim: count >= 2 iff there exists an index i and a matching such that ... Alternative simpler: The number of matchings is >= 2 iff we can find two distinct index sequences. Two distinct index sequences (i_1<...<i_m) and (j_1<...<j_m) matching B. They differ, so there's a first position where they differ; then there's some position where one is larger... Hmm.

Simpler: count >= 2 iff exists k in [1,m-1] such that there's a matching where we can move element k to a different position while keeping validity? Hmm, let me think differently.

Alternative: If two distinct matchings exist, then there's a matching where exactly one element differs? Not exactly, but consider two matchings that differ; take the one minimizing the sum of indices maybe. Hmm.

Let's think: Suppose there are two distinct matchings X and Y. Let p be the largest index where X_p != Y_p... Hmm, actually let's think about: since they're distinct, there exist adjacent-in-the-difference positions. Consider taking two matchings minimizing |set difference|... Standard trick: if two matchings differ, then there exist two matchings that differ in exactly one position? Let's check: A = 1 1 2 1, B = 1 1. Matchings: (1,2),(1,3),(1,4),(2,3),(2,4). Differences: e.g. (1,2) and (1,3) differ in one position. In general, if X and Y differ, let p be the smallest index with X_p != Y_p. Then X_1..X_{p-1} = Y_1..Y_{p-1}. Since X_p != Y_p, say X_p < Y_p. Then we can consider Z = (X_1,...,X_{p-1}, X_p', Y_{p+1},...) where we replace X_p by some index between X_p and Y_p that matches B_p? Hmm, not necessarily valid.

Better approach: think of it as: number of matchings >= 2 iff there's a "swap": an index i in [1,m-1] and two indices u < v with A[u]==A[v]==B[i]... hmm.

Actually, let's think of a cleaner characterization. Consider the greedy from right: R[m], R[m-1], ..., R[1]. And greedy from left: L[1..m]. If a matching exists, then count >= 2 iff there exists k such that we can "wiggle" at position k: i.e., there exist indices u<v in the matching... 

Let's think of it as: A matching is valid iff i_k in (R[k+1], L[k] ... ) hmm. Actually, set of valid matchings: i_k with constraints i_1 < i_2 < ... < i_m and A[i_k] = B[k]. Count >= 2 iff there exists a valid matching where some i_k can be changed to a different value i_k' still valid. Given a fixed valid matching, the flexibility at position k: given i_{k-1} and i_{k+1} fixed (or boundaries), we need another index j != i_k with i_{k-1} < j < i_{k+1} and A[j] = B[k]. So: count >= 2 iff exists a valid matching and position k such that there are at least two indices j in (max(i_{k-1},0), i_{k+1}) with A[j]=B[k]... but we need existence.

Simplest: count >= 2 iff there exist k in [2,m] and indices such that... Let's use a different approach: count >= 2 iff we can find a matching that isn't the greedy-leftmost one? Hmm, that's not right either.

Let me think about a DP with a smarter structure. Actually, there's a classic trick: the answer is Yes iff there exist positions i < j in A with A[i] == A[j] that can both serve... Hmm.

Think: two distinct matchings X, Y. Let p be the largest index with X_p != Y_p. For indices > p, X_q = Y_q. So X_p < Y_p (or >). WLOG X_p < Y_p. Then for q = p+1: X_{p+1} = Y_{p+1} > Y_p > X_p. Fine. And X_p < Y_p both match B_p, and Y_p ... hmm, X_{p-1} < X_p.

Now, consider the matching X' = (X_1,...,X_{p-1}, Y_p, X_{p+1}, ...). Is it valid? Need X_{p-1} < Y_p: yes since X_{p-1} < X_p < Y_p. Need Y_p < X_{p+1}: X_{p+1} = Y_{p+1} > Y_p. Yes! So X' is valid, and X' differs from X exactly at position p... well, differs at p (Y_p vs X_p) — and also need Y_p != X_p, yes. Hmm but X' vs Y differ in more places. But we get: there exist two valid matchings differing only at position p (both valid). Wait, X and X' differ only at p? X has X_p at position p, X' has Y_p; other positions same. Yes. So X and X' both valid and differ only in position p.

So: count >= 2 iff there exist p, and two distinct indices u ≠ v with A[u]=A[v]=B[p], u<v, and a valid "context": i.e., there exists a valid partial matching ending before u (for position p-1) and a valid partial matching starting after v (for position p+1)? Careful: we need u and v both between X_{p-1} and X_{p+1}... Actually from the argument: X' = (X_1..X_{p-1}, Y_p, X_{p+1}..) valid means we need X_{p-1} < Y_p < X_{p+1}. So both X_p and Y_p lie strictly between X_{p-1} and X_{p+1}. So the condition is: exists p (1<=p<=m) and indices u < v with A[u]=A[v]=B[p], and a valid matching of B[1..p-1] entirely within positions < u, and valid matching of B[p+1..m] within positions > v.

Hmm, this is a two-sided condition. Equivalent: there exists p and u<v both equal to B[p] such that (prefix B[1..p-1] can be matched in A[1..u-1]) and (suffix B[p+1..m] can be matched in A[v+1..N]).

Let's define: for a prefix match: L[k] = greedy earliest end index for matching B[1..k]. Prefix B[1..p-1] matchable in A[1..u-1] iff L[p-1] <= u-1 (for p>=2; for p=1 always true). 

For suffix: R[k] = greedy latest start index for matching B[k..m] going right-to-left... define R[k] = the largest index such that B[k..m] can be matched in A[R[k]..N]. Suffix B[p+1..m] matchable in A[v+1..N] iff R[p+1] >= v+1.

So condition: exists p in [1,m] and u < v with A[u]=A[v]=B[p], L[p-1] <= u-1 (i.e., u >= L[p-1]+1) and R[p+1] >= v+1 (v <= R[p+1]-1).

So for each p, we need to know: is there a value B[p] appearing at least twice in A within the range [lo_p, hi_p] where lo_p = L[p-1]+1 (or 1 if p=1), hi_p = R[p+1]-1 (or N if p=m)?

Wait, but careful: L[p-1] is the greedy earliest end; if prefix is matchable in A[1..u-1] iff earliest end L[p-1] <= u-1. Yes, greedy property. Similarly, R[p+1] = greedy latest start for suffix B[p+1..m]; matchable in A[v+1..N] iff R[p+1] >= v+1. Yes.

So: for each p, check whether value B[p] occurs at least twice in A[max(1,L[p-1]+1) .. R[p+1]-1]. Wait, but for p=1 and p=m we need prefix/suffix trivially matched. For p=1: L[0]=0 so lo=1. For p=m: R[m+1] = N+1 so hi = N.

Hmm, but this condition is: exists u<v both = B[p] with u >= lo and v <= hi. So count of occurrences of B[p] in A[lo..hi] >= 2.

To compute this efficiently: For each distinct value, we have sorted list of positions. For each p, binary search count of occurrences in [lo_p, hi_p] >= 2. That's O(N log N). 

But wait — is this condition also sufficient? If we find u<v both equal B[p] in range with prefix matchable before u and suffix matchable after v, then we can construct two distinct matchings: prefix-greedy + u + suffix-greedy-after-v and prefix-greedy + v + suffix-greedy-after-v. These are two distinct matchings. Yes, sufficient. And we showed necessity above (any two distinct matchings give such u<v,p). Wait, in the necessity direction, we derived that X and X' differ only at p, with X_p, Y_p distinct indices both equal B[p]... but I derived from X and Y (two distinct matchings) that X' exists and differs from X at p. But do both X and X' have "prefix matchable before u" trivially — yes since X itself is a valid matching. So X_p and Y_p... wait I need u<v with u,v >= lo_p and <= hi_p where lo_p and hi_p are defined by greedy. Since X_{p-1} < u and X is a valid matching, prefix B[1..p-1] matched in A[1..X_{p-1}] ⊂ A[1..u-1], so L[p-1] <= X_{p-1} < u, so u >= L[p-1]+1 = lo_p. Good. Similarly suffix. So yes, the condition is necessary and sufficient.

Alternatively, there's a much simpler known solution to this problem (AtCoder ABC ... hmm). Actually I recall this problem: AtCoder "AGC 025 ... "? Hmm. Let me recall: This is ABC 168? Actually I think it's from AtCoder Beginner Contest... "Two Sequences"? Hmm. Let me think about the intended solution: I believe it's O(N) with a simple DP over counting matchings with early termination? Actually there's a simpler characterization:

Simple check: greedy match from left gives L[1..m] (must all exist). Greedy match from right gives R[1..m]. If there's any k where... Hmm, the simple check "L[m] != R[m]" isn't correct in general? Let's test: A = 1 2 1, B = 1 2. L = [1,2], R = [1,2] (last occurrence of 2 is index 2, then last occurrence of 1 before index 2 is index 1). So L[m]==R[m]==2, count=1, answer No. Good.

Counterexample attempt: A = 1 1 2, B = 1 2. L: L1 = 1 (first 1), L2 = 3 (first 2 after 1) → L2=3. R: last 2 at 3, last 1 before 3 at index 2 → R = [2,3]. R[2] = 3 = L[2]. Count = 1 → No. OK matches sample 3? No, sample 3 is B=(2,1): no match at all.

Consider A = 1 2 2 1, B = 1 2. L = [1,2]. R: last 2 at 3, last 1 before 3 is index 2 → R=[2,3]. R[2]=3 != L[2]=2 → Yes. Count: (1,2),(1,3) = 2 → Yes. Good.

But is L[m]==R[m] equivalent to uniqueness? Suppose L[m] != R[m]. Then count >= 2? Hmm, consider the case where greedy from left ends earlier than greedy from right ends. Hmm, I recall a standard result: the number of matchings >= 2 iff there's a way to shift... Let me think of a potential counterexample: A = 2 1 1, B = 1 1? L=[1,2], R: last 1 at 3, then previous 1 before 3 at 2 → R=[2,3]. L[2]=2 != R[2]=3 → Yes. Count: (1,2),(1,3),(2,3)=3 → Yes. Good.

Counterexample: A = 1 2 1 3, B = 1 2. L=[1,2], R=[3? no] last 2 is index 2, last 1 before 2 → index 1. R=[1,2]. Equal. Count = 1. Good.

Hmm, but consider: L[m] < R[m] but count = 1? If L and R are different matchings (as sequences of indices), then count >= 2 — that's clear if L is a valid matching and R is a valid matching and they differ. Is L always a valid matching (when a matching exists)? Yes: greedy leftmost. Is R always valid? Yes: greedy rightmost. So if L != R as tuples, count >= 2. Conversely if count >= 2, does L != R? Suppose L == R (unique greedy matching). Then the matching is unique? Hmm. Suppose there's another matching X != L=R. Take the largest p where X_p != L_p, with X_p < L_p (can't be > since L_p is the leftmost greedy... hmm, actually greedy leftmost L is minimal componentwise: L_p <= X_p for all p). Actually L_p is minimal over all matchings, since greedy leftmost matching dominates. So X_p > L_p for the largest differing p. Then X_{p+1} = L_{p+1} (if p<m) and L_{p+1} > X_p > L_p. Hmm, is that a contradiction? L_{p+1} is the leftmost greedy continuation from L_p. Since X_p > L_p and A[X_p] = B[p], then the greedy from L_p would find a position <= X_p for B[p+1]... but greedy finds the minimal position > L_p with A = B[p+1], which is L_{p+1} <= X_p < L_{p+1}? Contradiction. Wait, L_{p+1} is the minimal index > L_p with A = B[p+1]; since X_p > L_p and A[X_p]=B[p]... hmm that doesn't relate to B[p+1]. Let me redo: X matches B, X_{p+1} > X_p > L_p, and A[X_{p+1}] = B[p+1]. Greedy L_{p+1} = minimal index > L_p with A = B[p+1], so L_{p+1} <= X_{p+1}. That's consistent, not a contradiction. Hmm.

Let me reconsider. If p = m (the last position differs), then X_m > L_m = R_m. But R_m is the maximum index with A = B[m], so X_m <= R_m. Contradiction. So p < m. Then X_p != L_p with X_p > L_p, and X_{p+1} = L_{p+1}. Since A[X_p] = B[p] and A[L_p] = B[p], with L_p < X_p < X_{p+1} = L_{p+1}. Hmm, this is possible? E.g., A = 1 1 2, B = 1 2. L: L_1 = 1, L_2 = 3. X: X_1 = 2, X_2 = 3. Then L != X, but count = 2 ((1,3) and (2,3)). And R: last 2 = 3, last 1 before 3 = 2 → R = [2,3] = X. So L != R. Good, since R picks the rightmost.

Claim: if there are >= 2 matchings, then L != R. Suppose L == R = M. Since M is both leftmost-greedy and rightmost-greedy... Consider any other matching X. Take the largest p with X_p != M_p; then X_p > M_p (since M leftmost minimal) and for q>p, X_q = M_q. Also M_p > X_p... no. Since M is the rightmost greedy, M_p >= X_p? Rightmost greedy is maximal componentwise, so M_p >= X_p. Consistent with X_p > M_p?? No! Contradiction: X_p > M_p contradicts maximality of M_p. Wait, is rightmost greedy maximal componentwise? R_m = max index with A = B[m], and X_m <= R_m. R_{m-1} = max index < R_m with A = B[m-1]; X_{m-1} < X_m <= R_m, so X_{m-1} is a candidate, so R_{m-1} >= X_{m-1}. By induction (going backwards), R_k >= X_k for all k. Yes. So R is maximal componentwise. So X_p > R_p contradicts maximality. Hence if a second matching exists, L != R.

So the simple solution: compute leftmost greedy match L (check all exist), compute rightmost greedy match R, and answer Yes iff both exist and L != R. That's O(N) with dictionaries mapping value → list of positions (or pointer per value).

Let me verify with sample 3: A = 1 1 2, B = 2 1. Left greedy: need B[1]=2: first occurrence of 2 is index 3. Then need B[2]=1 after index 3: none. So no matching → "No". Correct.

Implementation:
- Read N, M, A list, B list.
- Precompute for each value: sorted positions list, and use bisect for forward search; for backward search use bisect on reversed or use dict of lists with pointer.

Left greedy: pos = 0 for B[1]; find first occurrence of B[1] at index >= 0. Then for each next, find first occurrence > current. Use bisect on positions lists. O(M log N).

Right greedy: start with last occurrence of B[m], then find last occurrence of B[m-1] < current, etc. Using bisect on positions list: idx = bisect_left(positions[v], current, hi) ... find largest index < current: i = bisect_left(pos_list, current) - 1.

Let's code:

```python
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]
    B = data[2+n:2+n+m]
    # keep as bytes tokens for hashing - they're the same values as strings? 
```

Careful: values as strings — A_i and B_i are both integers in range 1..1e9, given presumably without leading zeros, so string comparison as dict keys is fine. But safer to convert to int. n up to 2e5, conversion fine.

Let's convert to ints.

```python
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))
    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i)
    # left greedy
    cur = -1
    for b in B:
        lst = pos.get(b)
        if not lst:
            print("No"); return
        i = bisect_left(lst, cur+1)
        if i == len(lst):
            print("No"); return
        cur = lst[i]
    L = cur  # end position of left greedy
    # right greedy
    cur = n
    ok = True
    for b in reversed(B):
        lst = pos.get(b)
        if not lst:
            print("No"); return
        i = bisect_left(lst, cur-1)  # first index with pos >= cur-1... hmm
```

For backward: we want largest index j < cur with A[j] == b. lst is sorted positions of b. i = bisect_left(lst, cur) gives first index with lst[i] >= cur; then candidate j = lst[i-1]; need i-1 >= 0. Then cur = lst[i-1]. Since we already established existence overall... but careful, existence overall doesn't guarantee each step works in the greedy direction — actually right greedy works backwards: if a matching exists, then R is well-defined at each step. Yes since R_m >= X_m, R_{m-1} >= X_{m-1} etc., so each R_k exists if a matching exists. Similarly L.

Then compare: L (leftmost end) vs R (rightmost start of last element)? Actually we want to compare the full matchings, but comparing just the last element positions suffices? Hmm: L_end vs R_end. If L_end != R_end, then the tuples differ (last components differ) → answer Yes. If L_end == R_end, does that imply L == R as tuples? Hmm. Let's think: L is minimal componentwise, R maximal componentwise. If L_m == R_m... Does that force L_k == R_k for all k? Suppose L_k < R_k for some k. Then consider... Hmm, L_m vs R_m: L_m <= X_m <= R_m always. If L_m == R_m, is L_k == R_k?

Counterexample: A = 1 2 3, B = 1 3? L: first 1 at 0, then first 3 after 0 = 2. R: last 3 at 2, then last 1 before 2 = 0. Equal both. Fine.

Try: A = 1 1 3, B = 1 3. L: L_1 = 0, L_2 = 2. R: R_2 = 2, R_1 = 1. L = (0,2), R = (1,2). L_2 == R_2 == 2 but tuples differ! Count = 2 ((0,2) and (1,2)) → answer Yes. But comparing only last element would say No. So we need to compare full tuples. OK.

So compute both full tuples, or check: count >= 2 iff L != R. So compute L tuple and R tuple and compare. M up to 2e5, storing tuples is fine.

Alternatively simpler: compute L array and R array, compare elementwise, output Yes if any differ (and both exist).

Even simpler alternative: use the characterization derived earlier. But the two-greedy approach is simple enough.

Actually even simpler: we could just check if there's any k where L_k != R_k. Let's just compute both lists.

Let me write the code:

```python
import sys
from bisect import bisect_left
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))
    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i)
    # left greedy
    left = []
    cur = -1
    for b in B:
        lst = pos.get(b)
        if lst is None:
            print("No"); return
        i = bisect_left(lst, cur+1)
        if i == len(lst):
            print("No"); return
        cur = lst[i]
        left.append(cur)
    # right greedy
    cur = n
    right = []
    for b in reversed(B):
        lst = pos[b]
        i = bisect_left(lst, cur) - 1
        # need i >= 0
        if i < 0:
            print("No"); return
        cur = lst[i]
        right.append(cur)
    right.reverse()
    print("Yes" if left != right else "No")

main()
```

Wait: bisect_left(lst, cur) - 1 gives the last index with lst value < cur. Correct.

Hmm, but wait: bisect_left(lst, cur) returns first index with lst[idx] >= cur, so lst[i-1] < cur. Yes.

Edge: if a matching exists then right greedy always finds i>=0. Fine.

Note that `pos` as defaultdict — using pos[b] creates entries; use pos.get for safety in left loop. Fine.

Also note the left loop: bisect_left(lst, cur+1) — find first position >= cur+1, i.e., > cur. Correct.

Performance: O((N+M) log N) — fine.

Let me double check the claim once more with tricky case: A = 1 1 1, B = 1 1. L = (0,1), R = (1,2). Different → Yes. Count = 3 → Yes. Good.

A = 1 2, B = (1,2): L = (0,1), R = (0,1) → No, count = 1. Good.

A = 2 2 2, B = 2 2: L=(0,1), R=(1,2) → Yes, count = 3. Good.

Another tricky: A = 1 2 1 2, B = (1,2): L=(0,1), R=(2,3) → Yes. Good.

Also verify uniqueness proof once more: count >= 2 → L != R. Proof: R is componentwise maximal among all matchings, L componentwise minimal. If L == R, then any matching X satisfies L <= X <= R = L, so X = L, unique. Hence count >= 2 implies L != R. And if L != R then at least two matchings. Correct.

Let's also handle possible trailing issues: input might have M values on second line. Fine.

Write final code.
</thinking>

## Approach

**Key insight:** Let `L` = the leftmost-greedy matching (greedily match `B` from the left, always taking the earliest possible position) and `R` = the rightmost-greedy matching (greedily match `B` from the right, always taking the latest possible position).

- If no matching exists at all, greedy from the left fails.
- `L` is componentwise **minimal** among all valid matchings, and `R` is componentwise **maximal**.
  - *Proof sketch (for R):* `R_m` = last occurrence of `B_m` ≥ any `X_m`; going backwards, if `X_{k} < X_{k+1} ≤ R_{k+1}`, then greedy picks `R_k ≥ X_k`.
- Therefore if `L == R`, every matching `X` satisfies `L ≤ X ≤ R = L`, so it's unique. If `L != R`, we already have two distinct matchings.

So the answer is **Yes** iff a matching exists and `L != R` (as index tuples — comparing only the last element is not enough, e.g. `A=1 1 3, B=1 3`).

Implementation: store positions of each value in sorted lists, then binary search for "first position > cur" (left greedy) and "last position < cur" (right greedy). Total `O((N+M) log N)`.

```python
import sys
from bisect import bisect_left
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i)

    # left greedy matching
    left = []
    cur = -1
    for b in B:
        lst = pos.get(b)
        if not lst:
            print("No")
            return
        i = bisect_left(lst, cur + 1)
        if i == len(lst):
            print("No")
            return
        cur = lst[i]
        left.append(cur)

    # right greedy matching
    right = []
    cur = n
    for b in reversed(B):
        lst = pos.get(b)
        if not lst:
            print("No")
            return
        i = bisect_left(lst, cur) - 1
        if i < 0:
            print("No")
            return
        cur = lst[i]
        right.append(cur)
    right.reverse()

    print("Yes" if left != right else "No")

main()
```