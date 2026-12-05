<thinking>
Standard DP: dp[j] = number of ways to match first j elements of B, but cap at 2 (or check >= 2).

dp[0]=1; for each a in A: for j from M down to 1: if a == B[j-1]: dp[j] += dp[j-1], capped.

O(N*M) too slow for 2e5. Need faster.

Better approach: count subsequences with DP but capped at 2. Still O(N*M) = 4e10 worst case. Need a smarter approach.

Alternative: The count of subsequences of A equal to B being >= 2. Known trick: greedy check — the count is >= 2 iff ... hmm.

Common trick: use "prefix/suffix" approach? Counting distinct matchings can be huge. We only need to know if count >= 2. 

Idea: Let's define greedy: match B in A greedily leftmost. That gives one match. Is there another? Consider the standard: the number of ways >= 2 iff there exist two different matchings.

Alternative approach: DP with capping using dictionaries but the number of states is M which is large. However, we can note: dp[j] >= 1 only for j in a set. Hmm, dp[j] could be nonzero for many j.

Hmm, but there's a known trick: since we only care whether count >= 2, we can do DP where dp[j] capped at 2, and we can note that dp[j] values are monotone-ish? Not necessarily.

Actually a known efficient approach: think of it as: number of occurrences of B as subsequence >= 2. 

Alternative: use the "second match" idea: The total count >= 2 iff there exists a position i such that the match using a different index... Hmm.

Let's think: Let g(j) = smallest index such that B[1..j] matches as subsequence in A[1..g(j)] (greedy leftmost match). Greedy gives minimal end position for each prefix. Any matching of B[1..j] ends at position >= g(j)? Actually the minimal end position of prefix j is g(j), and set of valid end positions for prefix j is an interval-ish? Not exactly an interval but if position p works for prefix j, then... hmm, is it true that every position q with g(j) <= q <= (max end) works? Not necessarily: consider A = "ab", B = "ab": prefix 1 end positions {1}, prefix 2 end positions {2}. g(1)=1, g(2)=2. Every position >= g(j) works for prefix j? Counter: A = "aba", B="ab": prefix 1 ends at {1,3}, g=1, prefix 2 ends at {2,3}, g=2. Position 2 >= g(1)=1 but "a" doesn't match at position 2. So not interval.

But we know: if there are at least 2 matchings, then... hmm. Let's think about a DP formulation with counting capped, using bitsets! We can represent dp as a bitset where bit j is set if dp[j] >= 1... but we need counts capped at 2.

Actually here's a trick: count >= 2 iff the number of matchings >= 2. We can compute with two "layers": Layer 1 = set of (j) reachable with exactly one way? Hmm.

Alternative approach: use the greedy uniqueness. Think of the matchings: The set of matchings forms a distributive lattice structure? 

Simpler idea: count matchings modulo nothing but cap at 2, using a different DP: Let f(j) = number of ways to match B[1..j] as a subsequence of A, capped at 2. Note f(j) >= 1 requires j matchable. Define positions.

Key insight: dp[j] values: dp[j] >= 2 iff there are two matchings. Hmm.

Let me think about bitset approach for a DP over "last position". Alternative: Let's think about a different characterization.

Let pos(j) = greedy leftmost match end for prefix j (0 if impossible). Then a matching exists iff pos(M) exists. Number of matchings >= 2: Let's think about "the second matching". 

Claim: count >= 2 iff there exists j in [1, M-1] such that we can match B[1..j] ending at position p and then... Hmm complicated.

Alternative known solution to this exact problem (AtCoder ABC 210 D? No...). Let me recall: This is ABC 202? Actually it's "ABC 214 F"? Hmm. Let me think: "There is a sequence A ... Determine whether there are at least two subsequences of A that match the sequence B" — This might be ABC 205 or a JOI problem. Possibly AtCoder AGC? Let's just design an efficient algorithm.

DP with capping but restricted to reachable states: The number of j with dp[j] >= 1... could be up to M. So O(N*M) worst.

Better: Let's define for each element value v, the sorted list of positions in A with that value. Then process B: we need to count pairs of matchings.

Hmm, think of it as: count >= 2. Consider two distinct matchings M1 and M2 (index sets). They differ. Let's think about the "canonical" leftmost greedy matching G. Any matching differs from G. 

Let's think about the structure: consider matchings as increasing sequences. Two distinct matchings p = (p_1<...<p_M) and q = (q_1<...<q_M). They agree up to some index t-1 and then differ. Hmm.

Alternative: DP counting capped at 2, but note dp[j] >= 2 implies... Let me think about a cleverer reformulation.

Observation: dp[j] = sum over positions p with A[p] = B[j] of dp_prev_at_position... Standard: dp[j][p] = number of ways to match B[1..j] with B[j] at position p. dp[j][p] = [A[p]==B[j]] * sum_{p' < p} dp[j-1][p']. Let S[j][p] = sum_{p'<=p} dp[j][p']. Then dp[j][p] = [A[p]==B[j]] * S[j-1][p-1].

We only care whether total >= 2. Capping: cap each dp value at 2 and sums at... but sums can be large, capping at 2 for sums: S[j][p] capped at 2? That's fine because sums are monotone increasing in p and if we only need to know whether >=2... Actually careful: capping intermediate sums at some value is fine if the final answer only depends on comparisons >= 2 and monotone structure. Since all values are nonnegative and monotone, capping at 2 everywhere works (min-homomorphism). But complexity still O(N*M).

Hmm, but with the structure: dp[j][p] is nonzero only when A[p] = B[j]. And S[j][p] is a prefix-sum. Note S[j][p] as function of p: it's a step function that changes only at positions p where A[p]=B[j] and dp[j][p] >= 1.

Let's think of a different approach: The total count >= 2 iff we can find two matchings. Equivalent: exists a position where... 

Let me think about a "next occurrence" DP. Hmm.

Alternative approach using the idea: count >= 2 iff the greedy match is not unique. Consider the greedy match G: positions g_1 < g_2 < ... < g_M (leftmost). Suppose there's another matching p. Consider the largest index t such that p_t = g_t? Or the smallest index where they differ.

Case: if p_1 > g_1, then A[g_1] = B_1 and A[p_1] = B_1 with g_1 < p_1, and then B[2..M] must match in A[p_1+1..], i.e., greedy from p_1 works. Hmm, that's recursive.

Let's think differently: count >= 2 iff there exist j and two positions... 

Actually, here's a cleaner idea: Let's compute for the reversed problem: define R[j] = greedy rightmost match of B[j..M] in A, i.e., the largest index such that B[j..M] matches as subsequence of A[R[j]..N]... Actually define the earliest-start matching from the right: for suffix B[j..M], the minimal start position (greedy from right). Similarly for prefix.

A matching exists using positions p_1<...<p_M. Count >= 2 iff there's an index t where we can "shift". Specifically, a matching is determined; consider matchings that use prefix greedy for B[1..t] and suffix greedy for B[t+1..M]? Hmm, but two matchings might differ in multiple places.

Claim: If there are >= 2 matchings, then there are two matchings that... hmm not necessarily sharing a split point. Let's think: matchings p and q distinct. Let t be the smallest index where p_t != q_t. WLOG p_t > q_t (i.e., q takes earlier). Then p_1..p_{t-1} = q_1..q_{t-1}, and q_t < p_t. Then B[t] appears at q_t and at p_t with q_t < p_t. Also B[1..t-1] matches before q_t and B[t..M] matches from p_t onward. Hmm, we have: prefix B[1..t-1] ends before q_t, and suffix B[t..M] starts at p_t (using q). Wait for q: q_t < p_t so B[t..M] matches starting at q_t too? B[t] at q_t, then q_{t+1} > q_t... but is q_{t+1} >= p_t? Not necessarily. Hmm.

Let's just think about the DP complexity more carefully with a smarter data structure.

Alternative approach: Since dp[j] capped at 2, note that once dp[j] >= 2 for some j... hmm, dp isn't monotone in j.

Let's think: number of j such that dp[j] >= 1 — the set of prefix lengths that can be matched. That set could be all of 0..M.

Hmm, but here's a thought: use bitset convolution? Let's think about the following: dp[j] >= 2 iff there are two ways. 

Think of it as: count = number of pairs. Let's compute via a different recursion: Let c(j) = dp[j] (count of ways to match prefix j). c(j) = sum over occurrences p of B[j] in A of c'(p) where c'(p) = number of ways to match B[1..j-1] using positions < p.

Note c'(p) = total ways of matching B[1..j-1] within A[1..p-1]. As p increases, c'(p) is non-decreasing.

So c(j) = sum over occurrences p of B[j]: T_{j-1}(p-1) where T_{j-1}(x) = number of ways to match prefix j-1 in A[1..x].

We want to know if c(j) >= 2 for j = M. Note if c(j) >= 2 for j = M we answer yes.

Note: c(j) >= 2 requires either two occurrences p1<p2 of B[j] with T_{j-1}(p1-1) >= 1 and T_{j-1}(p2-1) >= 1, or one occurrence with T_{j-1}(p-1) >= 2.

Hmm, this seems like we need the full function T_{j-1}, which is a step function with up to N breakpoints. That's O(N*M) worst.

Let me search memory: This is AtCoder ABC 231? Hmm. "Two subsequence" ... Let me think it might be from AtCoder Beginner Contest with constraint N <= 2e5 which suggests O(N log N) solution.

Key insight attempt: The answer is Yes iff the greedy match is not unique... Let's think about when the count is exactly 1. Count is 1 iff there's exactly one matching. Hmm.

Alternative insight: count >= 2 iff there exists an index i in A such that A[i] appears twice "usable"? Let's think about a simple characterization:

Consider the greedy leftmost match G = (g_1,...,g_M). Suppose there's another matching P. Consider the largest index t with P_t = G_t... Actually consider the first index t where P_t > G_t (they must differ; P_t < G_t impossible since G is greedy minimal: g_t <= p_t for all t). So P_t > G_t for the first differing t.

Then: G_1..G_{t-1} = P_1..P_{t-1}, and P_t > G_t, both equal B_t. Also G_t is the leftmost occurrence of B_t after G_{t-1}. So there's another occurrence of B_t after G_{t-1} (namely P_t) but... hmm, careful: if P_t is not the immediate next occurrence after G_t, then we could also use the immediate next occurrence q with G_t < q < P_t; but does B[t+1..M] match after q? Since it matches after P_t > q, yes it matches after q too. So WLOG we can assume P_t is the immediate next occurrence of B_t after G_t.

So: count >= 2 iff there exists t in [1..M] such that:
- B[1..t-1] matches in A[1..G_{t-1}] (greedy, always true for t-1 <= M by greedy definition), specifically G_{t-1} is the greedy end.
- Let q = next occurrence of B_t strictly after G_t (the greedy next occurrence). Then B[t+1..M] matches as a subsequence of A[q+1..N].

Hmm but wait — we also need the first t-1 elements to be matched with exactly G? Actually no! We need: there exist matchings using prefix B[1..t-1] matched before G_{t-1} — but the greedy match of B[1..t-1] ends at G_{t-1}, so yes, we can always match B[1..t-1] ending at positions <= G_{t-1} < q. And then B_t at q, and then B[t+1..M] after q. That gives a valid matching P that differs from G at index t (since P_t = q > G_t). So if such a t exists, count >= 2.

Conversely, if count >= 2, we showed there's a matching P that agrees with G up to t-1 and P_t = q (next occurrence after G_t) and P matches B[t+1..M] after q. So the condition holds. 

So the algorithm: compute greedy leftmost match G. Then compute suffix greedy: for each t, whether B[t+1..M] matches as a subsequence of A[q+1..N] where q = next occurrence of B_t after G_t. Actually more simply: define S[t] = true if B[t..M] matches as a subsequence starting at some position > G_{t-1} ... hmm let me define properly.

Let's define: for suffix, compute h(t) = the minimal start position s such that B[t..M] matches as subsequence of A[s..N]? Greedy from right: match B[M] rightmost... Let's define R[t] = the smallest index r such that B[t..M] occurs as a subsequence of A[r..N] — computed by: R[M+1] = 1 (or 0-based convenience), R[t] = smallest index r such that A[r] = B[t] and R[t+1] <= r+1. Hmm, that's "earliest possible start".

Actually the condition we need: exists occurrence q of B_t at position q > G_t such that B[t+1..M] matches in A[q+1..N]. Define E[t+1] = smallest start position such that B[t+1..M] matches starting at >= that position. Then condition: exists q > G_t with A[q]=B_t and q+1 >= E[t+1], i.e., q >= E[t+1] - 1.

So we need, for value v = B_t, an occurrence q in the range [max(G_t+1, E[t+1]-1), N]. Using sorted position lists with binary search.

Let me define things carefully with 1-indexed arrays.

A[1..N], B[1..M].

Greedy prefix: G[0] = 0; G[t] = smallest index > G[t-1] with A[G[t]] = B[t]. If none, G[t] = INF (no match at all → answer No).

If G[M] doesn't exist, answer No.

Suffix: define E[t] = smallest index s in [1..N+1] such that B[t..M] matches as a subsequence of A[s..N]. E[M+1] = 1. For t from M down to 1: E[t] = smallest s such that exists r >= s with A[r] = B[t] and r+1 >= E[t+1]. Let r_min = smallest index r >= E[t+1] with A[r] = B[t]. Then E[t] = r_min (or INF if none). Wait but s could be smaller than r_min? No: s must be <= r for the match starting at r, and we want smallest s. Smallest s = smallest r that works? Since if match starts at r >= E[t+1]+1, then s = r works, and smaller s also works actually! If B[t..M] matches in A[s..N] with s < r, that's also fine (a larger suffix range). Wait we want smallest s such that it matches in A[s..N]; larger s means smaller range. Since matching in A[s..N] implies matching in A[s'..N] for s' <= s. So the smallest s such that it matches is s=1 if it matches anywhere. That's not what we want.

We want the opposite: define F[t] = largest index s such that B[t..M] matches as subsequence of A[s..N]. Then condition "exists q with A[q]=B_t, q > G_t, and B[t+1..M] matches in A[q+1..N]" becomes: exists occurrence q of B_t with q > G_t and q+1 <= F[t+1]. I.e., q <= F[t+1] - 1. So we need an occurrence of B_t in the range (G_t, F[t+1]-1], i.e., [G_t+1, F[t+1]-1].

F[t+1] = largest start index such that B[t+1..M] matches in A[start..N] = greedy rightmost match: match B[M] at rightmost occurrence, B[M-1] at rightmost occurrence before it, etc. So F[t+1] = position of rightmost greedy match of B[t+1..M], call it r_{t+1}; then F[t+1] = r_{t+1}. Actually the largest s such that it matches in A[s..N]: if the rightmost greedy match has its first element at position r, then matching in A[s..N] requires s <= r. And for s = r it works (that particular match is inside A[r..N]). So F[t+1] = r_{t+1} where r is the first element of the rightmost-greedy match. For t+1 = M+1, F = N+1 (empty matches trivially, any s works, so F[M+1] = N+1).

So compute rightmost greedy match: R[M+1] = N+1; for t = M down to 1: R[t] = largest index < R[t+1] with A[R[t]] = B[t]. Then F[t+1] = R[t+1] for t+1 <= M, and F[M+1] = N+1.

Then for each t from 1 to M: if G[t] exists (all G exist since G[M] exists implies all previous exist), q range = [G[t]+1, R[t+1]-1] where R[M+1] = N+1 so range = [G[t]+1, N]. Check if there's an occurrence of B[t] in that range using sorted positions list and binary search (bisect). If yes for any t, answer Yes; else No.

Wait, but I should double check the reduction. We need: existence of two distinct matchings. I argued: since greedy G is componentwise minimal (g_t <= p_t for any matching p), and if P != G, let t be the first index where they differ; then p_t > g_t. Then consider q = the smallest occurrence of B_t strictly greater than g_t. Hmm, I claimed we can replace p_t with q and still have a valid matching. Is that right? We need B[t..M] to match after q. We know B[t..M] matches using p_t, p_{t+1}, ..., p_M with p_t < ... So B[t] at p_t and B[t+1..M] after p_t. Since q < p_t and A[q] = B_t, then B[t+1..M] matches after p_t > q, so yes it matches in A[q+1..N]. Great. And B[1..t-1] matches before q since g_{t-1} < g_t < q... wait we need B[1..t-1] matched at positions < q. We have p_1..p_{t-1} = g_1..g_{t-1} < g_t < q. Yes. So P' with q at index t is a valid matching, and it differs from G at index t (P'_t = q > g_t). So indeed there's a matching that differs from G. 

Conversely if there exists t and occurrence q of B_t in [g_t+1, ...] such that B[t+1..M] matches in A[q+1..N], then combining prefix B[1..t-1] (matched greedily ending at g_{t-1} < g_t < q) with q and the suffix match gives a matching different from G at index t. So count >= 2. 

So the condition is exactly: exists t in [1..M], exists occurrence q of B_t with q > g_t and q <= F(t+1) - 1 where F(t+1) is the rightmost-greedy start position of B[t+1..M] (or N+1 if t=M... wait for t=M, B[M+1..M] is empty, and we need B[M] at q, and no suffix constraint: q can be anything > g_t and <= N). R[M+1] = N+1 so range upper bound = N. Good.

But careful: R[t+1] must exist (i.e., B[t+1..M] must be matchable). If B[t+1..M] doesn't match in A at all, then R[t+1] doesn't exist; then the range should be empty. Handle with a flag.

Also need G[t] to exist for all t: if G fails at some point, no matchings at all → No.

Let me also double check: q must be an occurrence of B_t, and the range is [g_t+1, R[t+1]-1]. R[t+1]-1 >= q means q+1 <= R[t+1] means the suffix B[t+1..M] matches within A[q+1..N] since it matches within A[R[t+1]..N] ⊆ A[q+1..N]. Yes correct.

Complexity: O(N log N) with binary searches, or O(N) with pointers.

Let's implement:

Read N, M, A list (1-indexed via prepending dummy), B list.

positions: dict value -> sorted list of indices.

Compute greedy leftmost: g = 0; for t in 1..M: use bisect in positions[B[t]] for first > g. If none, print No and return. Else g = that.

Wait, but if greedy fails then answer is No (no subsequences at all). Correct.

Compute rightmost greedy: r_next = N+1; R = [None]*(M+2); R[M+1] = N+1; for t = M down to 1: find largest index < r_next with A = B[t]. If none: R[t] = None (meaning suffix from t doesn't match). Else R[t] = that index; r_next = R[t].

Actually careful: for t=M down to 1, r_next should be R[t+1] (start position of the rightmost greedy match of B[t+1..M]) — but wait, we need the largest index < R[t+1]. Hmm: is the rightmost greedy correct? The rightmost greedy: match B[M] at the largest possible position, then B[M-1] at the largest position less than that, etc. This yields the matching with maximum first position? I believe greedy from the right maximizes each position, giving the maximum possible p_1. Yes standard.

Then F[t+1] = R[t+1] (the first element of rightmost greedy match of B[t+1..M]) — for t+1 <= M, R[t+1] is defined (else suffix unmatchable → skip t). For t = M, F = N+1.

Then for each t: upper = R[t+1]-1 if t+1 <= M and R[t+1] is not None else N (for t=M, upper = N). Actually if t < M and R[t+1] is None then no occurrence possible → skip. Also if t = M, upper = N.

Hmm wait: for t+1 <= M with R[t+1] existing, upper = R[t+1] - 1.

Then check existence of occurrence of B[t] in [g_t + 1, upper]. Use bisect on positions[B[t]]: lo = bisect_left(list, g_t+1), hi = bisect_right(list, upper); if lo < hi → Yes.

Since we iterate t and can break early.

Let's store g array. Memory: N, M up to 2e5, fine.

Edge: M = 1: then G[1] = first occurrence, R[2] = N+1 → upper = N; need occurrence > g_1: i.e., B_1 appears at least twice. Correct: two subsequences of length 1 matching B iff B_1 appears at least twice. Good.

Sample 1: A = [1,2,1,2], B = [1,2]. positions: 1->[1,3], 2->[2,4]. Greedy: g_1=1, g_2=2. R: R[2]=4 (largest index with A=2 → 4), R[1] = largest index < 4 with A=1 → 3. Then for t=1: upper = R[2]-1 = 3; range for value 1: [2,3] → occurrence 3 exists → Yes. Correct.

Sample 2: A=[1,2,1], B=[1,2]. positions 1->[1,3], 2->[2]. greedy g1=1,g2=2. R[2]=2, R[1]=1. t=1: upper=R[2]-1=1; occurrences of 1 in [2,1] → none. t=2: upper=N=3; occurrences of 2 in [3,3] → none. Output No. Correct.

Sample 3: A=[1,1,2], B=[2,1]. greedy: g1 = first occurrence of 2 = 3; g2 = first occurrence of 1 after 3 → none → No. Correct.

Now let's write the code with fast input reading.

import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))
    # positions 1-indexed
    from collections import defaultdict
    pos = defaultdict(list)
    for i, v in enumerate(A, 1):
        pos[v].append(i)
    # greedy leftmost
    g = [0]*(m+1)
    cur = 0
    for t in range(1, m+1):
        lst = pos.get(B[t-1])
        if not lst:
            print("No"); return
        i = bisect_right(lst, cur)
        if i == len(lst):
            print("No"); return
        cur = lst[i]
        g[t] = cur
    # rightmost greedy
    R = [0]*(m+2)
    R[m+1] = n+1
    nxt = n+1
    for t in range(m, 0, -1):
        lst = pos.get(B[t-1])
        # largest index < nxt
        if not lst:
            R[t] = -1
            nxt = 0  # signal
            # Actually if none exists, suffix unmatchable
            continue  # hmm careful
        i = bisect_left(lst, ...)
    
Let me handle: for t from m down to 1: we need largest index < nxt in pos[B[t-1]]. If nxt is 0/negative, meaning suffix t+1 unmatchable, then t also unmatchable. Use nxt = -1 sentinel meaning none.

Implementation:
    nxt = n+1  # rightmost greedy start boundary: we search for largest index < nxt
    valid = True
    for t in range(m, 0, -1):
        if nxt < 1:
            R[t] = 0  # invalid
            continue
        lst = pos.get(B[t-1], [])
        i = bisect_right(lst, nxt - 1)  # largest index <= nxt-1
        if i == 0:  # empty list
            R[t] = 0
            nxt = 0
            continue
        R[t] = lst[i]
        nxt = R[t]

Careful: R[t] = 0 means invalid. But also note for t=m, nxt = n+1 → search largest index <= n → fine.

Then:
    for t in range(1, m+1):
        if t == m:
            upper = n
        else:
            if R[t+1] == 0: continue
            upper = R[t+1] - 1
        lst = pos[B[t-1]]
        lo = bisect_left(lst, g[t]+1)
        hi = bisect_right(lst, upper)
        if lo < hi:
            print("Yes"); return
    print("No")

Wait — also need to consider t where g[t] exists; all exist since greedy succeeded.

Hmm, but there's a subtlety: for t < m where R[t+1] exists but is invalid... handled.

Also: is it possible that R[t+1] == 0 due to genuine unmatchability while suffix B[t+1..M] actually... no, R computed correctly.

Wait, one more check: R[t] invalid but for t we skip; but the suffix from t+1 might still be matchable even if... no, if B[t+1..M] is matchable, R[t+1] is valid. And R[t] invalid implies R[t+1] valid possibly (if B[t] has no occurrence before R[t+1]). Then for t-1, we need R[t] which is invalid → skip. Correct: because if B[t..M] doesn't match at all, then certainly the constraint fails.

Hmm, careful: R[t] = 0 means B[t..M] is not matchable as a subsequence of A. Then for index t-1, upper = R[t]-1 = -1 → skip. Correct since no occurrence q could satisfy q+1 <= something unmatchable.

Let me double check the "rightmost greedy" is really maximizing p_1. Claim: For a suffix B[t..M], the set of possible start positions (first matched index) is {1,...,F} ∩ valid where F = R[t]... Actually possible starts: p_t can be any index with A[p_t]=B_t and B[t+1..M] matchable after p_t. The maximum such p_t is obtained by greedy from right: choose p_M = largest occurrence of B_M, p_{M-1} = largest occurrence of B_{M-1} less than p_M, etc. Standard exchange argument shows this maximizes each p_i simultaneously, in particular p_t. So the max possible start of a match of B[t..M] is R[t]. Good, and F[t] = R[t] as defined (largest s such that match exists within A[s..N]).

Also need: matching within A[s..N] exists iff s <= R[t]. If s <= R[t], then the greedy-rightmost match lies within [R[t], N] ⊆ [s, N]. Yes.

Great. Complexity O((N+M) log).

Also careful about pos dictionary lookups when value absent — use pos.get with default empty list.

Let me also handle memory: fine.

Now edge case: reading input where lines might have different splitting — using read().split() handles all.

Let me write final code.

import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]  # keep as bytes? Compare as bytes for equality — values are integers, but string comparison of bytes could differ (e.g., "1" vs "01")? Input values won't have leading zeros presumably, but to be safe convert to int.
    
Converting 2e5 ints is fine.

    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))

Then build pos.

Final code as described.

One more consideration: what if m > n? Constraint says m <= n. Fine.

Let me write it out.

def main():
    ...
    pos = defaultdict(list)
    for i in range(n):
        pos[A[i]].append(i+1)

Then the loops as described.

Print "Yes"/"No".

I'll write the final answer.
</thinking>

## Approach

Let `G[t]` be the greedy leftmost match of prefix `B[1..t]` (smallest possible position for `B[t]`). If greedy fails, there are **no** matches at all → `No`.

Key fact: for **any** valid matching `p`, we have `p_t ≥ G[t]` for all `t` (greedy is componentwise minimal). So if another matching `p ≠ G` exists, take the first index `t` where they differ — then `p_t > G[t]`. If `q` is the next occurrence of `B[t]` after `G[t]` (with `q < p_t`), the rest `B[t+1..M]` still matches after `q`. Hence:

> Answer is `Yes` ⟺ there exists `t` such that some occurrence `q` of `B[t]` satisfies `G[t] < q` **and** `B[t+1..M]` matches inside `A[q+1..N]`.

To check the suffix condition, compute the **rightmost greedy** match `R[t]` for each suffix `B[t..M]` (this maximizes every position, in particular the first one). Then `B[t+1..M]` matches inside `A[q+1..N]` exactly when `q + 1 ≤ R[t+1]`.

So for each `t` we just test (via binary search over the sorted position lists of each value) whether value `B[t]` occurs in the range `[G[t]+1, R[t+1]-1]`. Total complexity `O((N+M) log N)`.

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
        pos[A[i]].append(i + 1)   # 1-indexed positions, sorted

    # greedy leftmost match of prefixes
    g = [0] * (m + 2)
    cur = 0
    for t in range(1, m + 1):
        lst = pos.get(B[t - 1])
        if not lst:
            sys.stdout.write("No\n")
            return
        i = bisect_right(lst, cur)
        if i == len(lst):
            sys.stdout.write("No\n")
            return
        cur = lst[i]
        g[t] = cur

    # rightmost greedy match of suffixes; R[t] = max possible first position
    # R[t] == 0 means suffix B[t..M] is not matchable
    R = [0] * (m + 3)
    R[m + 1] = n + 1
    nxt = n + 1
    for t in range(m, 0, -1):
        if nxt < 1:
            R[t] = 0
            continue
        lst = pos.get(B[t - 1])
        if not lst:
            R[t] = 0
            nxt = 0
            continue
        i = bisect_right(lst, nxt - 1)
        if i == 0:
            R[t] = 0
            nxt = 0
            continue
        R[t] = lst[i]
        nxt = R[t]

    for t in range(1, m + 1):
        if t == m:
            upper = n
        else:
            if R[t + 1] == 0:
                continue
            upper = R[t + 1] - 1
        if upper <= g[t]:
            continue
        lst = pos[B[t - 1]]
        lo = bisect_left(lst, g[t] + 1)
        hi = bisect_right(lst, upper)
        if lo < hi:
            sys.stdout.write("Yes\n")
            return

    sys.stdout.write("No\n")


main()
```