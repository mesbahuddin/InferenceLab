<thinking>
We need to count number of matching subsequences, capped at 2. Standard DP: dp[j] = number of ways to match first j elements of B using prefix of A, capped at 2. Iterate over A elements, for each a, for j from M down to 1: if B[j]==a: dp[j] = min(2, dp[j] + dp[j-1]). That's O(N*M) which is too slow for 2e5.

Better approach: for each element value, keep sorted list of positions. Standard greedy: process B greedily using positions — the count of subsequences... Actually standard approach: compute for each i, the earliest match. Let's think.

Alternative: use the "positions" approach with lists. For matching counting, we can do dp where dp[j] is number of ways. To make it fast: for each value v, we have sorted list of positions in A where A_i = v. dp[j] += dp[j-1] contributions only where A position = B[j]. So process B: for j from M down to 1... hmm that's still per-element.

Better: think of it as: define f(j) = number of ways to match B[1..j] as subsequence using... Actually the standard trick: define last occurrence approach. Let's define cnt[j] = number of ways to match prefix of length j. Process A left to right: for each a at position i, we need to add dp[j-1] for all j where B[j] == a and A[i] == a. Group by value: for value a, let positions in B be list L_a. When processing A element a, for each j in L_a, dp[j] += dp[j-1]. That's still O(N * freq).

Hmm, but we only need to know whether count >= 2, so cap at 2. There's a neat approach: greedy check — find the greedy matching (earliest positions) of B in A. If greedy fails, answer No. Then, if greedy succeeds, check whether there's another way: there are at least two if we can "shift" — i.e., there exists a position where we could use a later occurrence. Specifically: compute the greedy match positions p_1 < p_2 < ... < p_M. Then there are ≥2 subsequences iff for some j < M, there is an occurrence of B_{j+1} in A strictly between p_j and p_{j+1}... Actually more precisely: the number of matches is > 1 iff there exists some j such that p_{j+1} > p_j + 1 (there's an extra element between p_j and p_{j+1} equal to B_{j+1})? Hmm, careful: if p_{j+1} > p_j+1 then there's an element at index p_j+1 ... but that element must equal B_{j+1} to give another match. Actually if there's an occurrence of B_{j+1} at index q with p_j < q < p_{j+1}, then using q instead of p_{j+1} gives another subsequence. Conversely, if the number of matches is ≥ 2, then... hmm, consider the lexicographically smallest greedy. Let me think again: the standard result — the number of matches is ≥2 iff the greedy match is not unique in the sense that... Let's think: Suppose there's another match q_1<...<q_M with q ≠ p. Let j be the smallest index where q_j ≠ p_j. Then q_j > p_j (since greedy is minimal prefix-wise? Actually greedy p_j ≤ q_j for all j by induction). So q_j > p_j. Then p_{j-1} < q_j ≤ q_{j+1}... hmm we want to show p_{j+1} ... Actually p_j < q_j means there's an index q_j with A[q_j] = B[j] and p_{j-1} < q_j? Since p_{j-1} ≤ q_{j-1} = p_{j-1}... wait q_{j-1} = p_{j-1}. And q_{j-1} < q_j, so p_{j-1} < q_j, and A[q_j] = B[j]. Then greedy p_j ≤ q_j; if p_j = q_j, then... we need j = 1 case handled.

Hmm, but the condition I want: existence of two matches ⟺ exists j with p_j < q ≤ p_{j+1} where... Let me just do the DP with a smarter approach.

Alternative smarter: count matches with capping using the "prefix sums over positions" approach:

Let's define for each value v, the sorted list of positions in A. Then define dp array over j. Process B from j=M down to 1? Not straightforward because dp[j] depends on dp[j-1] which depends on...

Actually, here's an efficient approach: iterate over A positions and for each element, we need to add contributions from dp[j-1] at positions j where B[j] equals that A element, but reversed order matters.

Standard technique: process positions of A from left to right, maintaining a Fenwick tree indexed by j where we store dp[j]. For A element at position i with value a, we need to add, for all j with B[j] == a, dp[j-1] to dp[j]. That's a "for each occurrence in B" operation, which could be many.

Hmm, but capping at 2 simplifies: dp values are in {0,1,2}. Actually we can think in terms of: dp[j] ≥ 1 means B[1..j] is a subsequence of A[1..i]. Number of matches capped at 2.

Simplest efficient approach: The greedy + check approach.

Claim: Let p be the greedy (earliest) matching. Total number of matches ≥ 2 iff there exists an index j ∈ [1, M] and position q with p_{j-1} < q < p_j... hmm let's re-derive.

Let's think differently. Count = sum over all valid matches. Another way: Let's define for the greedy match p_1,...,p_M. Consider the "next occurrence" function: given value v and start position s (exclusive), next occurrence of v after s. Greedy: p_1 = first occurrence of B_1; p_{j} = next occurrence of B_j after p_{j-1}.

Now, another match q exists iff there's an index j where q_j > p_j (with q_0 = 0). Since p is componentwise minimal among all matches, if q is a match then q_j ≥ p_j for all j? Let's verify: by induction q_j ≥ p_j. q_1 ≥ p_1 since p_1 is first occurrence. If q_{j-1} ≥ p_{j-1}, then p_j = next occurrence of B_j after p_{j-1} ≤ next occurrence after q_{j-1} ≤ q_j (since q_j is an occurrence after q_{j-1} ≥ p_{j-1}). Yes, p_j ≤ q_j.

Now count ≥ 2 iff exists j such that we can "diverge": Let j be minimal with q_j > p_j. Then q_j is an occurrence of B_j in A at a position > p_j, and also q_j ≤ q_{j+1} ... but more importantly, we need positions p_{j-1} < q_j. Since p_{j-1} = q_{j-1} < q_j. So there exists q with p_{j-1} < q < ... Actually q_j > p_j, so the "next occurrence after p_{j-1}" is p_j which is ≤ q_j - hmm, we want to know: is there an occurrence strictly between p_{j-1} and p_j? No, by definition of greedy. But q_j > p_j and q_j > q_{j-1} = p_{j-1} — that doesn't give an occurrence between p_{j-1} and p_j.

Hmm, so the divergence at position j means we skip to a later occurrence. Let's think about it as: matches correspond to choosing q_1<...<q_M. Equivalently: count ≥ 2 iff exists j and a position q such that q_j = q with p_{j-1} < q < p_{j+1}? Hmm.

Let's think: if the number of matches ≥ 2, take the lexicographically smallest? Let's think about the condition differently: The number of matches ≥ 2 iff there exists index j in [1, M-1]... Let's think: consider two distinct matches q and r. Let j be the smallest index where q_j ≠ r_j. Then q's first j-1 elements equal r's first j-1 elements. Then q_{j-1} < q_j < r_j (say) with A[q_j] = A[r_j] = B_j, and q_j > q_{j-1}. Then q_{j-1} is a common prefix position. Hmm, this suggests: count ≥ 2 iff there's some j such that there are two occurrences q < r of B_j with the property that B[1..j-1] can be matched ending exactly at q, and ... no.

Let me think about the direct condition: matches q_1<...<q_M. Distinct matches. Consider the DP counting with cap 2. Alternative simple efficient algorithm: 

Approach: For each j, define e[j] = minimal possible q_j (greedy) = p_j, and also define the "latest" match... Hmm.

Simplest known solution for this AtCoder problem (ABC 240? or similar — "Two Sequences"? Actually it's ABC 236? Let me recall: This is AtCoder ABC ... "Subsequence matching count ≥ 2"). The intended solution is likely a DP with the trick: dp[j] = min(2, ...) but processed cleverly, OR simply: the answer is Yes iff the greedy match exists AND there exists a "swap" opportunity.

Let me think about the swap idea: Given the greedy match p_1 < ... < p_M. Claim: count ≥ 2 iff there exists j ∈ [1, M-1] such that there's an occurrence of B_{j+1} at some position q with p_j < q < p_{j+1}. Wait but that means there's more than one occurrence right after p_j; but greedy takes the earliest. If we take a later occurrence q of B_{j+1} (with q < p_{j+1}), then the rest of the match from p_{j+2} onward still works since p_{j+1} < p_{j+2} and q < p_{j+1}, so we get a different subsequence. Yes! That direction works: if some j+1 has a later occurrence before p_{j+1}, we get ≥ 2 matches.

Conversely, suppose count ≥ 2. Take any two distinct matches. Consider the first index where they differ... Let's take match q (any match ≠ p). There's a smallest j with q_j > p_j. Since q_j is an occurrence of B_j after p_{j-1} (= q_{j-1}) and q_j > p_j, and p_{j+1} is the next occurrence of B_{j+1} after p_j. Hmm, we want to find an index where an alternative occurrence exists before the greedy next.

Case j = M: q_M > p_M, and q_M ... p_M is the last matched. Then is there another occurrence after p_{M-1}? Yes q_M > p_{M-1}. So the greedy p_M = first occurrence after p_{M-1}, but q_M is a later occurrence after p_{M-1}. That means the greedy for index M had a "later occurrence" but the condition I stated required q < p_{j+1} which doesn't exist for j+1 = M. So I need to handle the last index: condition should be "there exists j such that there are ≥ 2 occurrences of B_j in A after position p_{j-1}". Actually more generally: count ≥ 2 iff there exists j ∈ [1,M] such that the number of occurrences of B_j in A greater than p_{j-1} is ≥ 2 — where p_0 = 0. Hmm, is that right? If occurrence count after p_{j-1} is ≥2, then take the earliest p_j and second earliest q; then q > p_j, and we can continue matching from q greedily? We need to match B[j+1..M] after q. But greedy p_{j+1} might be < q. Hmm, then it may fail.

Hmm wait. Let's reconsider. If we choose q (second occurrence) at position j, we then need to match B_{j+1..M} after q. This may not be possible. So that condition isn't sufficient in general.

OK, let's reconsider: The correct characterization: Let's define for each j, R[j] = whether it's possible... Let's define g[j] = greedy earliest positions p_j (forward). Also define h[j] = latest possible positions going backwards: l_M = last occurrence of B_M, l_j = previous occurrence of B_{j-1} before l_{j+1}. If forward greedy succeeds and backward greedy succeeds, then at least one match exists.

Number of matches ≥ 2: Hmm, think about counting: Let's define f[j] = number of ways to match B[1..j] as a subsequence of A. f[0] = 1. f[j] = sum over positions q with A[q]=B[j] of (number of ways to match B[1..j-1] in A[1..q-1]).

Alternative: think of it as: total count ≥ 2 iff exists j such that f[j] ≥ 2. And f[j] computed via... 

Let's use a different tactic: count ≥ 2 iff exists j and positions q < r with A[q] = A[r] = B[j], such that B[1..j-1] matches in A ending at some position < q... hmm no, they'd share the same prefix match. Two distinct matches differ; let j be the first index where they differ. Then prefixes are the same: common q_1<...<q_{j-1}. Then q_j ≠ r_j. Both q_j and r_j are occurrences of B_j after q_{j-1}. So the count is ≥ 2 iff there exists j such that (B[1..j-1] is a subsequence of A) and there are ≥2 occurrences of B_j after ... hmm, but the prefix positions differ between different prefixes.

Let's define: S_j = set of positions e such that B[1..j] can be matched ending at e (i.e., there's a match q_1<...<q_j = e of B[1..j]). Then f[j+1] = sum over occurrences r of B_{j+1} with r > min... no: for each occurrence r of B_{j+1}, number of ways = number of matches of B[1..j] ending at position < r = |{e ∈ S_j : e < r}|. So f[j+1] = sum_{r occ of B_{j+1}} |S_j ∩ [1, r-1]|.

Let e_min = min S_j (the greedy p_j), and let c_j(r) = number of elements of S_j less than r. Then f[j+1] = sum over occurrences r of B_{j+1} of c_j(r).

Hmm. Note c_j is non-decreasing in r, c_j(r) = 0 for r ≤ p_j.

f[j+1] ≥ 2 iff there are two occurrences r1 < r2 of B_{j+1} with c_j(r2) ≥ 1 ... i.e., c_j(r2) ≥ 2, or two occurrences with c_j ≥ 1 each... Let's be careful: f[j+1] ≥ 2 iff sum ≥ 2. Since c_j(r) ≥ 0, sum ≥ 2 iff either (a) there exist two occurrences r1<r2 with c_j(r1) ≥ 1 and c_j(r2) ≥ 1, or (b) there is one occurrence with c_j(r) ≥ 2.

Note c_j(r) ≥ 1 means there's an element of S_j less than r, i.e., B[1..j] matches ending before r, i.e., B[1..j+1] is a subsequence ending at r. c_j(r) ≥ 2 means at least two ways to match B[1..j] ending before r.

Hmm, this suggests recursion. But there's an easier way to think: f[j+1] ≥ 2 iff the number of matches ≥ 2. Let's think about it as: the count of matches of B[1..j+1] is ≥ 2 iff (exists an occurrence r of B_{j+1} with c_j(r) ≥ 2) or (exists two occurrences r1 < r2 of B_{j+1} both with c_j ≥ 1). Hmm.

Simplify: define m_j = min element of S_j = p_j (greedy forward). Then c_j(r) ≥ 1 iff r > p_j (if S_j nonempty). So condition (a): the second occurrence of B_{j+1} (i.e., the second smallest occurrence greater than p_j) exists. I.e., there are at least 2 occurrences of B_{j+1} that are > p_j. Condition (b): there's an occurrence r with c_j(r) ≥ 2, i.e., f[j] restricted to matches ending before r is ≥ 2 — which relates to count of matches of B[1..j] being ≥ 2 in A[1..r-1].

Hmm, this is getting complex but there's a simpler characterization: I claim the count of matches ≥ 2 iff (forward greedy exists) AND (there exists j ≥ 1 such that ... ). Let's think about the structure differently.

Alternative simpler characterization: The set S_j (positions where B[1..j] can end) — is it an interval-like structure? S_j: if e ∈ S_j then any e' > e is also... no. Hmm, S_j isn't upward closed.

But note: c_j(r) = number of matches of B[1..j] ending before r. If S_j has a "minimal" element p_j, and c_j(r) ≥ 1 for r > p_j. Hmm.

Let's think about the simplest correct approach: since we only need to distinguish 0, 1, ≥2, maybe an O(N log N) DP using the following: for each j, we maintain dp[j] (capped at 2) as we sweep A. The issue is efficiency. But there's a classic trick: when dp[j] becomes 2 or when things stabilize...

Actually, here's a neat approach: the number of matches is at least 2 iff there exists a "swap": Let's define the greedy forward match p, and the greedy backward match from the right. Hmm.

Let me think about a cleaner characterization. Claim: count ≥ 2 iff there exists index j ∈ [1, M] and an occurrence r of B_j such that r > p_j (greedy position) and B[j..M] can be matched starting at positions after r... i.e., r can replace p_j. Since replacing p_j with r requires B[j+1..M] to be matchable after r. Since greedy from r: define forward greedy from position r for the suffix B[j+1..M]. If it succeeds, then we have a distinct match (since q_j = r > p_j differs).

So count ≥ 2 iff exists j with an occurrence r > p_j of B_j such that the suffix B[j+1..M] is a subsequence of A[r+1..N].

Hmm, that's a condition we could check with "suffix matching": define for each position, the maximal k such that B[M-k+1..M] is a subsequence of A[pos..N]. Standard: process from the right. Let's define R[i] = length of the longest suffix of B that is a subsequence of A[i..N]. Computed as: Let's define last occurrence lists. Process i from N down to 1: R[i] = ?

Actually standard technique: process from the right, define t[i] = the largest j such that B[j..M] is a subsequence of A[i..N]. Then t[N+1] = M. For i from N down to 1: if A[i] == B[t[i]]... hmm, careful: t[i] = max j such that B[j..M] ⊆ A[i..N]. t[i] ≥ t[i+1]. If A[i] == B[t[i]]... hmm, let's define: t[i] = the maximum index j such that B[j..M] is a subsequence of A[i..N]. Then either t[i] = t[i+1] or t[i] = t[i+1]+1 with B[t[i+1]+1]... Actually if A[i] == B[t[i+1]]... Let's define more carefully:

t[i] = max{ j : B[j..M] is a subsequence of A[i..N] }. Since A[i..N] ⊇ A[i+1..N], t[i] ≥ t[i+1]. And t[i] can be at most t[i+1] + 1: because B[t[i+1]+1..M] subsequence of A[i..N]. If it uses A[i], then A[i] = B[t[i+1]+1] and B[t[i+1]+2..M] ⊆ A[i+1..N] so t[i+1] ≥ t[i+1]+2-... hmm, let's just say t[i] ≤ t[i+1]+1? Suppose B[j..M] ⊆ A[i..N] with j = t[i] > t[i+1]+1. Then B[j..M] ⊆ A[i..N]; if it uses A[i], A[i]=B[j] and B[j+1..M] ⊆ A[i+1..N], so t[i+1] ≥ j+1 = t[i]+1 > t[i+1]+1, contradiction. If it doesn't use A[i], then B[j..M] ⊆ A[i+1..N] so t[i+1] ≥ j = t[i], contradicting j > t[i+1]+1. Good, so t[i] ∈ {t[i+1], t[i+1]+1}, and t[i] = t[i+1]+1 only if A[i] = B[t[i+1]+1] (when t[i+1]+1 ≤ M). Wait, need t[i] = t[i+1]+1 means B[t[i+1]+1..M] ⊆ A[i..N]; that requires... it could hold without A[i] being used, but then B[t[i+1]+1..M] ⊆ A[i+1..N] which contradicts maximality of t[i+1]. So indeed A[i] must be used, i.e., A[i] = B[t[i+1]+1].

So compute t from the right. Then B[j..M] ⊆ A[r+1..N] iff t[r+1] ≥ j.

Now the greedy forward p: p_j computed via next occurrence.

Then condition: exists j ∈ [1,M] such that there's an occurrence r of B_j with r > p_j and t[r+1] ≥ j+1 (with t[M+1] = M, meaning empty suffix trivially matchable — need t[r+1] ≥ j+1 to cover B[j+1..M]).

Hmm, but wait: is this condition both necessary and sufficient? Necessary: if count ≥ 2, take minimal j where two matches differ, q_j > p_j, and the match q uses r = q_j at index j and then q_{j+1},... after r, so B[j+1..M] ⊆ A[r+1..N]. Yes necessary. Sufficient: as argued, if such r exists, we get a distinct match. Yes.

But this requires, for each j, checking whether there's an occurrence r of B_j greater than p_j with t[r+1] ≥ j+1. That's potentially O(sum of occurrences) which could be O(N*M)? No — sum over j of |occurrences of B_j| ≤ N total (since each position in A contributes to exactly one value's occurrence list, but a value can appear in multiple B_j's...). Hmm, sum over j of number of occurrences of B_j in A can be O(N * M) in the worst case (e.g., A all same value, B all same value). So we need something smarter.

Hmm. Let's think about a cleaner overall approach.

Alternative approach via DP with capping using bit tricks / Fenwick? Let's think about the total count DP but note we cap at 2. Let's define d[j] = min(2, number of ways to match B[1..j] as subsequence of A). Process A left to right. For element a at position i, we update d[j] += d[j-1] for all j with B[j] = a. Since we cap at 2, once d[j] = 2 it stays 2. Also once d[j] = 1... hmm.

Key insight for efficiency: Note that the number of matches ≥ 2 iff there exist two matches. Equivalently: think of the greedy structure. Hmm.

Let me think about a different well-known approach: Since we cap at 2, we can think of the "first" match as the greedy match p_1 < ... < p_M, and ask: is there another? As established, we need: exists j, exists occurrence r of B_j with r > p_j, and B[j+1..M] ⊆ A[r+1..N].

Simplify: For each position r in A, define t[r+1] (as above). For each j, we need occurrence r of B_j with r > p_j and t[r+1] ≥ j+1.

Alternatively, think in terms of: consider the pair (j, r). Note that as j increases, p_j increases. Hmm.

Alternative formulation: Let's define for each position i in A, the value t[i] (longest suffix of B matchable from i). Condition: exists i such that A[i] = B_{t[i]}... hmm. Let's restate: We want to know if there's an alternative match differing from greedy. 

Alternative cleaner approach: think of the DP but with "positions": Let's define, for each j, the set S_j of positions e where B[1..j] can end. We know min S_j = p_j. Claim: S_j ⊇ ... hmm, S_j might be complicated but here's a thought: if e ∈ S_j and e' > e with... no.

Actually here's a nice property: Let's define S_j = set of positions where a match of B[1..j] can end. Then: e ∈ S_{j+1} iff A[e] = B_{j+1} and S_j ∩ [1, e-1] ≠ ∅ iff A[e] = B_{j+1} and e > p_j. So S_{j+1} = { e : A[e] = B_{j+1}, e > p_j }. 

So S_{j+1} is exactly the set of occurrences of B_{j+1} that are > p_j. And |S_{j+1}| ≥ 2 or S_j has ≥ 2 elements... The count of matches of B[1..j+1] = |S_{j+1}| = number of occurrences of B_{j+1} greater than p_j. Interesting! Because each match of B[1..j+1] is determined by... no wait, that's not the count. Let me recheck: The count of matches of B[1..j+1] = sum over occurrences r of B_{j+1} of |{matches of B[1..j] ending before r}|. And S_{j+1} as I defined = set of possible ending positions = { e : A[e] = B_{j+1}, exists match of B[1..j] ending before e } = {e : A[e]=B_{j+1}, e > p_j} (using that if any match of B[1..j] ends before e then the minimal one p_j < e). So S_{j+1} is the set of ending positions, not the count.

Count of matches = sum over e ∈ S_{j+1} of c_j(e) where c_j(e) = number of matches of B[1..j] ending before e. Hmm.

OK so let's think about count ≥ 2 more cleverly. Let cnt[j] = number of matches of B[1..j] (capped at 2). cnt[j] = sum_{e ∈ S_{j+1}} c_j(e).

Hmm. Let's think about when cnt[j] ≥ 2: either two distinct ending positions e1 < e2 in S_{j+1} each with c_j ≥ 1, or one e with c_j(e) ≥ 2.

Note that "c_j(e) ≥ 1" ⟺ e > p_j (as established). And "c_j(e) ≥ 2" means the number of matches of B[1..j] ending before e is ≥ 2, which is a "prefix count". 

Hmm, let's define P_j = number of matches of B[1..j] (total, capped). Then c_j(e) = number of matches of B[1..j] with last element < e.

Alternatively: Let's think about the problem from the "greedy twice" perspective: The two matches q and r: hmm.

Let me look up: This looks like AtCoder ABC 250 or "ARC"? Actually the problem statement "Determine whether there are at least two subsequences of A that match the sequence B" — this is AtCoder ABC 236 ... hmm, maybe it's from "ACL Contest"? I recall a problem like this. The intended solution might be simple: dp with counts capped, but with M up to 2e5 and N up to 2e5, O(NM) is too slow. Hmm. Unless there's a neat O(N) or O(N log N) trick.

Wait — maybe the intended solution: The number of matches is ≥ 2 iff we can find two matches; equivalently iff greedy match exists and for some j, the greedy p_{j+1} is not "forced". Hmm, let's think again about the condition: exists occurrence r of B_j with r > p_j and B[j+1..M] ⊆ A[r+1..N].

Let's simplify: B[j+1..M] ⊆ A[r+1..N]. We know B[j+1..M] ⊆ A[p_j+1..N] (from greedy). If r > p_j, then A[r+1..N] ⊆ A[p_j+1..N], so it's a subset condition, not automatic.

Hmm, but here's a thought: consider the largest j for which such r exists? Or note monotonicity: p_j is increasing in j. Let's think: For a fixed r, the condition B[j+1..M] ⊆ A[r+1..N] means j+1 ≤ t[r+1], i.e., j ≤ t[r+1] - 1.

So condition: exists i (position) with A[i] = B_j, j = index, r = i > p_j, and t[i+1] ≥ j+1.

So: exists i ∈ [1..N] and j such that B_j = A_i, j < ... with j ≤ t[i+1] - 1, and i > p_j, i.e., p_j < i.

So the condition is: exists i and j ≤ t[i+1]-1 with B_j = A_i and p_j < i.

Hmm. Now note: for a given i, we need some j ≤ T_i := t[i+1]-1 with B_j = A_i and p_j < i. 

Hmm, that's still complicated. Let's think about whether we can simplify: Note that if j ≤ T_i and p_j < i... 

Alternative approach: think of the "latest" match: define l[j] = greedy backward positions (latest possible). Then a match exists iff forward greedy succeeds. Hmm.

Let me think about a totally different, simpler characterization: count ≥ 2 iff there exist indices j < k and positions... Two matches q and r differing first at j: q_j > p_j... 

Hmm, alternative approach: Let's just compute the count using a different method: DP where dp[j] = number of matches, capped at 2, but computed via "for each j, iterate over occurrences of B_j that are > p_j" — the total work could be large.

Let's think about the total number of (j, e) pairs where e ∈ S_{j+1}: |S_{j+1}| = number of occurrences of B_{j+1} greater than p_j. Sum over j could be O(NM) worst case (A all 1's, B all 1's: then p_j = j, occurrences > p_j = N - j, sum = O(N^2)). So no.

Hmm, but with capping at 2, maybe there's a smarter incremental approach: The count ≥ 2 can be detected early. Let's think: Let's compute the greedy forward match. Then check for the condition using a smarter method.

Condition restated: exists j ∈ [1, M] and occurrence r of B_j with r > p_j and (t[r+1] ≥ j+1).

Let's define for each position r: T(r) = t[r+1]. Note t is non-increasing in r (t[r+1] ≥ t[r+2]... wait t is non-decreasing in i: t[i] ≥ t[i+1]. So T(r) = t[r+1] is non-increasing in r. Yes since t[i] ≥ t[i+1] for all i, so T(r) = t[r+1] ≥ t[r+2] = T(r+1). So T is non-increasing.

Condition: exists j, exists r with B_r-value = B_j, r > p_j, T(r) ≥ j+1.

Since T is non-increasing, for a fixed j, the set of r with T(r) ≥ j+1 is a prefix [1, X_j] where X_j is the largest r with t[r+1] ≥ j+1 (or empty). So condition: exists j such that there's an occurrence r of B_j in the range (p_j, X_j].

Hmm, so for each j, we need to check whether B_j occurs in A[p_j+1 .. X_j]. With a data structure: positions of each value in a sorted list, plus binary search. Total: for each j, one binary search: O(M log N). That works!

But wait, we also need p_j defined; if the greedy fails, output No.

Let me double check: p_j is greedy earliest position for B_j given B[1..j-1] matched greedily. X_j = largest r such that B[j+1..M] ⊆ A[r+1..N], i.e., t[r+1] ≥ j+1. Since T non-increasing, X_j = max{ r : t[r+1] ≥ j+1 }, which can be computed by binary search on the array t[2..N+1] (values t[i]).

Then check whether B_j has an occurrence in (p_j, X_j] using positions list + binary search (bisect). If yes for any j, output Yes else No.

Hmm wait, but is the condition "exists occurrence r of B_j with p_j < r ≤ X_j" correct and sufficient? Let's re-verify:

Given such r: r > p_j means r is a valid position for the j-th element if B[1..j-1] is matched greedily ending at p_{j-1} < p_j < r. So we can form prefix p_1,...,p_{j-1}, r. And B[j+1..M] ⊆ A[r+1..N] means we can complete. This gives a match differing from greedy at index j (since r ≠ p_j). So count ≥ 2. ✓.

Conversely, if count ≥ 2: there exist two distinct matches q and r (positions). Let j = min index where they differ, say q_j < r_j. Then B[1..j-1] matched by both: q_{j-1} = r_{j-1} = e (say). Also p_j ≤ q_j < r_j, so p_j < r_j. And B[j+1..M] is matched by q_{j+1},...,q_M which are all > q_j = r_j... wait, q_j = r_j (both are at index j with same value; positions may differ). Let me redo: q_j and r_j are both occurrences of B_j, with q_j < r_j. Then B[j+1..M] is matched by q_{j+1..M} which are all > q_j. So B[j+1..M] ⊆ A[q_j+1..N], so T(q_j) = t[q_j+1] ≥ j+1, so q_j ≤ X_j. And q_j > p_j (since p_j ≤ q_j and if p_j = q_j then... hmm, we need p_j < q_j or we can choose r_j). Let's take the smaller of the two positions: is q_j > p_j? If p_j = q_j, then consider r_j > p_j = q_j and T(r_j)? We know B[j+1..M] ⊆ A[q_j+1..N] ⊆ A[r_j... no, A[q_j+1..N] ⊇ A[r_j+1..N]. Hmm. Let's argue: since q_j = p_j and r_j > q_j, take the match with r_j at index j: B[j+1..M] matched after r_j, so T(r_j) ≥ j+1, so r_j ≤ X_j and r_j > p_j. So either way, we have an occurrence of B_j in (p_j, X_j]. ✓ 

Great, so the algorithm:
1. Read A, B, N, M.
2. Compute next occurrence arrays for values in B: For each value v, sorted list of positions in A. For j = 1..M, greedy: p_j = first occurrence of B_j after p_{j-1}. If none exists → No.
   Efficient: For each value v, keep a pointer into its position list (or use bisect). Use bisect on the sorted positions list: p_j = smallest element in pos[B_j] that is > p_{j-1}. Using bisect_right(list, p_{j-1}). O(M log N). Good.
3. Compute t[i] for i = 1..N+1 (t from right): t[N+1] = M; for i from N down to 1: t[i] = t[i+1] if not (t[i+1] < M and A[i] == B[t[i+1]+1]) else t[i+1]+1. Careful with indices: if t[i+1] + 1 ≤ M and A[i] == B[t[i+1]+1] then t[i] = t[i+1]+1 else t[i] = t[i+1]. Using 1-based B.
   Then T(r) = t[r+1] for r in 1..N.
4. Compute X_j = max{ r ∈ [1..N] : t[r+1] ≥ j+1 } — since t[r+1] is non-increasing in r, binary search. Or precompute: X_j for j from M down to 1 incrementally? Let's just do: define arr[i] = t[i] for i = 1..N+1, non-increasing. X_j = max{ r : arr[r+1] ≥ j+1 } = (max{ i : arr[i] ≥ j+1 }) - 1. Let Y = max index i in [1..N+1] with t[i] ≥ j+1; then X_j = Y - 1, and if no such i then X_j = 0.
   Actually simpler: we can compute for each i, t[i], then for each j find the largest i with t[i] ≥ j+1 by binary search on non-increasing array t[1..N+1].
5. For each j, check if there's an occurrence of B_j in positions range (p_j, X_j]: i.e., exists position q in pos[B_j] with p_j < q ≤ X_j. Using bisect: idx = bisect_right(pos[B_j], p_j); check idx < len and pos[B_j][idx] ≤ X_j.

Wait, but there's subtlety: I should double check that if the greedy fails (no p_j), then count = 0 → No. Yes.

Also, M=1 case: B = (B_1). Count = number of occurrences of B_1 in A. Condition: exists occurrence r of B_1 with r > p_1 and X_1 ≥ 1... t[r+1] ≥ 2 needed? For j=1, condition is T(r) = t[r+1] ≥ j+1 = 2, i.e., B[2..M] = empty (M=1) so trivially matchable. Let's check the t computation: t[i] = max j such that B[j..M] ⊆ A[i..N]. For i = N+1, B[M+1..M] = empty, so t[N+1] = M+1? Hmm, I defined t[N+1] = M. Let me redefine: t[i] = max{ j ∈ [1..M+1] : B[j..M] ⊆ A[i..N] } where B[M+1..M] is empty (j = M+1 gives empty, always true). So t[N+1] = M+1. Then B[j+1..M] ⊆ A[r+1..N] iff t[r+1] ≥ j+1 (with j+1 possibly = M+1 giving empty, always true). Good, so define t[N+1] = M+1, and for i from N down: if t[i+1] ≤ M and A[i] == B[t[i+1]] then t[i] = t[i+1] - ... hmm wait.

Let me redo the recurrence with this definition. t[i] = max j such that B[j..M] ⊆ A[i..N]. Equivalently, define u[i] = t[i] - 1 = "the smallest index j such that B[j..M] is NOT a subsequence of A[i..N]"... Let's think of it as: the longest suffix of B matchable in A[i..N] is B[t[i]..M] of length M - t[i] + 1.

Recurrence: t[i] = t[i+1] normally; t[i] can be smaller by 1 if A[i] == B[t[i+1] - 1] and t[i+1] - 1 ≥ 1, i.e., t[i] = t[i+1] - 1 when A[i] == B[t[i+1]-1] and t[i+1] ≥ 2. Hmm, let me re-derive: We want to know whether B[t[i+1]-1..M] ⊆ A[i..N]. Since B[t[i+1]..M] ⊆ A[i+1..N] ⊆ A[i..N]. Adding element B[t[i+1]-1] to the front: B[t[i+1]-1..M] ⊆ A[i..N] iff (A[i] == B[t[i+1]-1]) or (B[t[i+1]-1..M] ⊆ A[i+1..N]). The latter is false by maximality of t[i+1] (since t[i+1]-1 < t[i+1]). So t[i] = t[i+1]-1 iff t[i+1] ≥ 2 and A[i] = B[t[i+1]-1]. Wait, but also could t[i] be even smaller, like t[i+1] - 2? If A[i] == B[t[i+1]-1] and B[t[i+1]-1..M] ⊆ A[i..N] using A[i] for B[t[i+1]-1], then rest B[t[i+1]..M] ⊆ A[i+1..N], fine. Could t[i] = t[i+1] - 2 happen? That needs B[t[i+1]-2..M] ⊆ A[i..N]. If A[i] is used for B[t[i+1]-2], then B[t[i+1]-1..M] ⊆ A[i+1..N], contradicting maximality of t[i+1] (as t[i+1]-1 < t[i+1]). If A[i] not used, same contradiction. So no. Good.

So: t[N+1] = M+1. For i from N downto 1: if t[i+1] ≥ 2 and A[i] == B[t[i+1]-1]: t[i] = t[i+1]-1 else t[i] = t[i+1].

Check with M=1: t[N+1] = 2. For i = N: if t[i+1]=2 ≥ 2 and A[N] == B[1] → t[N] = 1 else 2. Good. So t[i] = 1 if B[1] occurs in A[i..N], else 2.

Then condition for j=1: exists occurrence r of B_1 with r > p_1 and t[r+1] ≥ 2. Since p_1 is the first occurrence, any second occurrence r satisfies t[r+1] ≥ 2 (as B[2..1] empty, always matchable → t[r+1] ≥ 2 always since t ≤ M+1 = 2 and t ≥ ... hmm, t[i] ≥ 2 means B[2..M] = B[2..1] empty which is always a subsequence, so t[i] ≥ 2 always? No: t[i] is defined as max j such that B[j..M] ⊆ A[i..N], and for j = M+1 the set is empty → always true, so t[i] ≤ M+1 always true... The max j: since j=M+1 always works, t[i] could be M+1 if nothing else works. So t[i] ranges in [1, M+1] and t[i] ≥ 2 iff ... hmm, t[i] could be 1 or more. Condition t[r+1] ≥ j+1 = 2 means B[2..M] ⊆ A[r+1..N]; for j=1, M=1, B[2..1] = empty → always true. And t[i] ≥ 2 is always true?? Let's check: t[i] = max j with B[j..M] ⊆ A[i..N]. If B[1..M] ⊆ A[i..N], then t[i] = 1. Otherwise t[i] ≥ 2 (since B[2..M] is a suffix... is B[2..M] ⊆ A[i..N] necessarily? Not necessarily! If B[2..M] isn't a subsequence of A[i..N], then t[i] = M+1 (empty). Hmm, so t[i] = M+1 means only the empty suffix works.

OK so with the definition, t[i] = j means B[j..M] is the longest matchable suffix. Condition t[r+1] ≥ j+1 correctly means B[j+1..M] ⊆ A[r+1..N] because matchability of B[j+1..M] implies t[r+1] ≥ j+1 (t is the max, and B[j+1..M] matchable means t[r+1] ≥ j+1 as t[r+1] is the smallest such j). Yes correct.

Now, X_j = max{ r : t[r+1] ≥ j+1 }. Since t is non-decreasing as i decreases... t[i] ≥ t[i+1] (as established). So the array t[1], t[2], ..., t[N+1] is non-increasing. So {i : t[i] ≥ v} is a prefix [1, I_v]. Then X_j = I_{j+1} - 1 where I_v = max index i with t[i] ≥ v (0 if none, but t[N+1] = M+1 ≥ v for v ≤ M+1, so for v ≤ M+1, I_v ≥ N+1). For j+1 ≤ M+1, i.e., j ≤ M, always fine: I_{j+1} ≥ N+1 so X_j ≥ N. Wait that would mean X_j = N for all j ≤ M, which is wrong!

Hmm, let me recheck: t[i] = M+1 when nothing is matchable. Then t[i] ≥ j+1 is satisfied for all i where t[i] = M+1... but t[i] = M+1 means B[M+1..M] (empty) matchable — trivially true, but it also means B[M..M] not matchable, i.e., B_M doesn't occur in A[i..N]. So the condition "t[r+1] ≥ j+1" doesn't correctly capture "B[j+1..M] ⊆ A[r+1..N]"! Because t[r+1] = M+1 > j+1 but B[j+1..M] may not be matchable.

Right — I need t to be defined as: t[i] = the smallest j such that B[j..M] is NOT a subsequence of A[i..N]. Then B[k..M] ⊆ A[i..N] iff k ≥ t[i]. And t[i] ∈ [1, M+1] where t[i] = M+1 means everything is matchable. Hmm, with this definition: t[i] = min{ j : B[j..M] not subsequence of A[i..N] }. Since matchability is monotone in j (if B[j..M] matchable then B[j'..M] matchable for j' > j), the set of j where matchable is an up-set. So t[i] = min non-matchable j. B[k..M] matchable iff k ≥ t[i]. 

Recurrence: t[N+1] = M+1 (nothing matchable except empty, so min non-matchable = M+1). For i from N down: t[i] = t[i+1] unless A[i] can extend: B[t[i+1]-1..M] matchable in A[i..N]? We computed: iff A[i] == B[t[i+1]-1] (and t[i+1] ≥ 2). Hmm wait, but that's not right either: B[t[i+1]-1..M] ⊆ A[i..N] iff A[i]==B[t[i+1]-1] (since without A[i], it's not matchable by minimality of t[i+1]... min non-matchable is t[i+1], so B[t[i+1]-1..M] is not matchable in A[i+1..N]). So if A[i] == B[t[i+1]-1] and t[i+1] ≥ 2, then B[t[i+1]-1..M] ⊆ A[i..N], and then we need to check whether B[t[i+1]-2..M] ⊆ A[i..N] — which requires A[i] == B[t[i+1]-2] as well, but A[i] can only equal one value... unless B[t[i+1]-1] == B[t[i+1]-2]. Hmm! So if A[i] equals both, then we might extend by 2? Let's check: B[t[i+1]-2..M] ⊆ A[i..N]: A[i] = B[t[i+1]-2], then need B[t[i+1]-1..M] ⊆ A[i+1..N] — but that's false (min non-matchable is t[i+1]). Or A[i] not used: also false. So no. So indeed the recurrence t[i] = t[i+1] - 1 if (t[i+1] ≥ 2 and A[i] == B[t[i+1]-1]) else t[i+1] holds. Good.

Now, is this t array monotone? t[i] ≥ t[i+1]? If A[i..N] ⊇ A[i+1..N], then anything matchable in A[i+1..N] is matchable in A[i..N], so the min non-matchable j for A[i..N] is ≤ that for A[i+1..N]: t[i] ≤ ... hmm, wait. min non-matchable: A[i..N] has more matchable, so the min non-matchable index is smaller: t[i] ≤ t[i+1]. Hmm! That's the opposite direction from what I said. Let me recheck: as i decreases, A[i..N] gets bigger, more things matchable, so the smallest non-matchable j decreases. So t[i] ≤ t[i+1]. So t is non-decreasing in i. Let's double check with the recurrence: t[i] = t[i+1] or t[i+1]-1. Yes, so t[i] ≤ t[i+1]. Good.

So now: condition B[j+1..M] ⊆ A[r+1..N] iff j+1 ≥ t[r+1] iff t[r+1] ≤ j+1.

Since t is non-decreasing in i, {r : t[r+1] ≤ j+1} is a prefix [1, X_j] with X_j = (max index i with t[i] ≤ j+1) - 1. Compute via binary search on non-decreasing array t[1..N+1], or precompute.

Alternatively: define for each j, X_j = largest r such that t[r+1] ≤ j+1. We can compute this with two pointers as j increases: j+1 increases → t[r+1] ≤ j+1 more easily satisfied → X_j non-decreasing in j. Two-pointer: start r = 1; for j from 1 to M: advance r while r+1 ≤ N+... hmm, let me think: X_j = max r ∈ [0..N] such that t[r+1] ≤ j+1 (with r=0 meaning t[1] ≤ j+1, or X_j = 0 if t[1] > j+1). Since t[1] = min over whole array. Two pointers: as j increases, threshold j+1 increases, so X_j increases. Use pointer: start with cur = 0; for each j, while cur+1 ≤ N and t[cur+2] ≤ j+1: cur += 1. That's O(N + M).

Let me verify with a sample. Sample 1: N=4, M=2, A = [1,2,1,2], B = [1,2].
t[5] = M+1 = 3. i=4: A[4]=2; t[5]=3 ≥ 2 and B[t[5]-1] = B[2] = 2 == A[4]=2 → t[4] = 2. i=3: A[3]=1; B[t[4]-1] = B[1] = 1 == 1 → t[3] = 1. i=2: A[2]=2; B[t[3]-1] = B[0] — t[3]=1 so t[i+1] ≥ 2 fails → t[2] = t[3] = 1. i=1: A[1]=1, t[2]=1 → t[1] = 1.
So t = [1,1,1,2,3] for i=1..5. Check monotone non-decreasing ✓.

Greedy: p_1 = first occurrence of B_1=1 after 0 → position 1. p_2 = first occurrence of 2 after 1 → position 2. Greedy succeeds.
Now for j=1: X_1 = max r with t[r+1] ≤ 2: t[2]=1 ≤2 ✓, t[3]=1 ✓, t[4]=2 ≤ 2 ✓, t[5]=3 > 2 ✗. So X_1 = 3. Occurrences of B_1 = 1: positions 1, 3. Need occurrence in (p_1=1, 3]: position 3 ✓ → Yes. Correct (answer Yes).

Sample 2: N=3, M=2, A=[1,2,1], B=[1,2].
t[4]=3. i=3: A[3]=1, B[t[4]-1]=B[2]=2 ≠ 1 → t[3]=3. i=2: A[2]=2, B[t[3]-1]=B[2]=2 == 2 → t[2] = 2. i=1: A[1]=1, B[t[2]-1]=B[1]=1 == 1 → t[1] = 1.
t = [1,2,3,3]. Hmm, monotone non-decreasing ✓. Wait t[3]=3 and t[4]=3 ✓.
Greedy: p_1 = 1 (A[1]=1), p_2 = 2 (A[2]=2). 
j=1: X_1 = max r with t[r+1] ≤ 2: t[2] = 2 ≤ 2 ✓; t[3] = 3 > 2 ✗. So X_1 = 1. Occurrences of 1 in (1, 1]: none. j=2: X_2 = max r with t[r+1] ≤ 3: t[2]=2 ✓, t[3]=3 ✓, t[4]=3 ✓ → X_2 = 3. Occurrences of B_2 = 2 in (p_2=2, 3]: A[3] = 1, no occurrence of 2. So answer No ✓.

Sample 3: A=[1,1,2], B=[2,1]. Greedy: p_1 = first occurrence of 2 → position 3. p_2 = first occurrence of 1 after 3 → none. So No ✓.

Great.

Now, let's double check the necessity argument once more with the corrected characterization: if count ≥ 2, take two distinct matches q, r; let j = first index where they differ, WLOG q_j < r_j. Then B[1..j-1] matched ending at common position e = q_{j-1} = r_{j-1}. p_j ≤ q_j (greedy minimality). If p_j < q_j: we need q_j ≤ X_j, i.e., t[q_j + 1] ≤ j+1, i.e., B[j+1..M] ⊆ A[q_j+1..N]: true since q_{j+1},...,q_M are occurrences after q_j. And q_j is an occurrence of B_j in (p_j, X_j]. ✓. If p_j == q_j: then r_j > p_j, and B[j+1..M] ⊆ A[r_j+1..N] (from match r), so t[r_j+1] ≤ j+1 → r_j ≤ X_j. So r_j is an occurrence in (p_j, X_j]. ✓.

Great, the characterization is correct.

Now implementation details for performance: N, M up to 2e5. Python. Steps:

1. Read input fast with sys.stdin.buffer.
2. Build positions dict: from collections import defaultdict; pos = defaultdict(list); for i, a in enumerate(A): pos[a].append(i). Positions appended in increasing order, so lists are sorted.
3. Greedy: prev = 0; for j in range(M): v = B[j]; lst = pos.get(v); if not lst: print No. Use bisect: idx = bisect_right(lst, prev); if idx == len(lst): fail; prev = lst[idx].
   O(M log N) — fine.
4. Compute t array: t = [0]*(N+2), 1-indexed for A. t[N+1] = M+1. For i from N downto 1: if t[i+1] >= 2 and A[i] == B[t[i+1]-1]: t[i] = t[i+1]-1 else t[i] = t[i+1]. This is O(N). Need B 1-indexed: B1 = [0] + B.
5. Two pointers for X_j: For j from 0 to M-1 (0-indexed j → 1-indexed j+1): threshold = j+1 (1-indexed j+1 → j+1 in 0-index terms? Let's be careful).

Let me use 0-indexed arrays: A[0..N-1], B[0..M-1]. t[i] for i in 0..N: t[i] = min j (0-indexed into B, with j = M meaning "empty suffix") such that B[j..M-1] is NOT a subsequence of A[i..N-1]. So t[N] = M. Recurrence: for i from N-1 downto 0: if t[i+1] ≥ 1 and A[i] == B[t[i+1]-1]: t[i] = t[i+1]-1 else t[i] = t[i+1].

Condition: B[j..M-1] ⊆ A[i..N-1] iff j ≥ t[i].

Greedy (0-indexed): prev = -1; for j in 0..M-1: find smallest position p ≥ prev+1 with A[p] = B[j]; if none → No.

X_j (0-indexed) = max r ∈ [-1..N-1] such that B[j+1..M-1] ⊆ A[r+1..N-1], i.e., t[r+1] ≤ j+1 (with r+1 ≤ N). Note for r = N-1, t[N] = M ≥ j+1 unless j+1 > M i.e. j = M... j ≤ M-1 so j+1 ≤ M, so t[N] = M ≥ j+1 always ✓. So X_j ≥ N-1 for all j in [0, M-1]. Good, X_j is at least N-1 (i.e., r can be N-1). Hmm, but then the condition "occurrence of B_j in (p_j, X_j]" with X_j = N-1 for the last j = M-1: p_{M-1} < N-1 and occurrences of B_{M-1} greater than p_{M-1}... but if p_{M-1} = N-1 there's no occurrence in range. Fine.

Hmm wait, but for j = M-1 (last element), the condition is that there's an occurrence r of B_{M-1} with r > p_{M-1}, since B[j+1..M-1] is empty → always matchable → X_{M-1} = N-1. Yes that's right: if there's a later occurrence of the last element of B after the greedy position of it, then count ≥ 2. Correct.

Two pointer computation of X_j: since t is non-decreasing in i (t[i] ≤ t[i+1]), the condition t[r+1] ≤ j+1 for r from 0..N-1 i.e., indices i = r+1 from 1..N. As j increases, j+1 increases, so more r's satisfy. X_j non-decreasing in j. Pointer approach:

cur = 0 (meaning X = cur). For j = 0: we need max r with t[r+1] ≤ 1. Hmm, we can just do: ptr = 0; for j in range(M): while ptr + 1 < N and t[ptr + 2] <= j + 1: ptr += 1. Hmm let me define: X_j = max r such that t[r+1] ≤ j+1, r ranges 0..N-1. Equivalently i = r+1 ranges 1..N, max i with t[i] ≤ j+1, minus 1.

Initialize ptr = 0 (r = 0 as initial guess). Actually let's compute: for each j, we want largest r. Since X_j ≥ N-1 always (shown above), we could simplify: X_j = N-1 for all j?! Wait, we showed t[N] = M ≥ j+1 for j ≤ M-1. So r = N-1 always satisfies. So X_j = N-1 always! Then the condition simplifies to: exists occurrence r of B_j with r > p_j. Wait, but that can't be right because in sample 2 we found answer No but occurrences of B_1 = 1 at positions 1 and 3 (1-indexed), p_1 = 1, so occurrence 3 > 1 → would say Yes. But the answer is No. So X_1 must be 1 in 1-indexed = 0 in 0-indexed, not N-1 = 2.

Let me recheck: 0-indexed: A = [1,2,1] (indices 0,1,2), B = [1,2] (indices 0,1). t[3] = M = 2. i=2: A[2]=1; t[3]=2 ≥ 1 and B[t[3]-1] = B[1] = 2 ≠ 1 → t[2] = 2. i=1: A[1]=2; B[t[2]-1] = B[1] = 2 == A[1] → t[1] = 1. i=0: A[0]=1; B[t[1]-1] = B[0] = 1 == A[0] → t[0] = 0.
So t = [0, 1, 2, 2] for i = 0..3.

Condition for j=0: max r with t[r+1] ≤ j+1 = 1: t[1] = 1 ≤ 1 ✓ (r=0), t[2] = 2 > 1 ✗ (r=1). t[3] = 2 > 1 ✗ (r=2). So X_0 = 0. Ah, so t[N] = M = 2 and j+1 = 1 < 2, so t[N] ≤ j+1 fails. I made an error: t[N] = M ≥ j+1 requires j+1 ≤ M, true, but the condition is t[r+1] ≤ j+1, i.e., M ≤ j+1 → only when j = M-1. I had the inequality direction confused. Let me redo.

Condition: B[j+1..M-1] ⊆ A[r+1..N-1] iff (j+1) ≥ t[r+1]. So we need t[r+1] ≤ j+1. Right. So the set {r : t[r+1] ≤ j+1} — since t is non-decreasing, and we need t[i] ≤ j+1 which holds for small i (since t non-decreasing, small i → small t). So it's a prefix of r values. As j increases, j+1 increases → more r satisfy → X_j non-decreasing. Good, two pointers work. And X_j may be less than N-1. Good, that matches sample 2.

OK so I need to be careful. Let me redo the sample 1 in 0-indexed: A = [1,2,1,2], B=[1,2], N=4, M=2. t[4] = 2. i=3: A[3]=2, B[t[4]-1]=B[1]=2 == → t[3] = 1. i=2: A[2]=1, B[t[3]-1]=B[0]=1 == → t[2]=0. i=1: A[1]=2, t[2]=0 → t[2] ≥ 1 fails → t[1] = t[2] = 0. i=0: t[1]=0 → t[0] = 0.
t = [0,0,0,1,2].
Greedy: p_0 = 0 (A[0]=1), p_1 = 1 (A[1]=2). 
j=0: X_0 = max r with t[r+1] ≤ 1: t[1]=0 ✓, t[2]=0 ✓, t[3]=1 ✓, t[4]=2 ✗. So X_0 = 2. Occurrences of B_0=1: positions 0, 2. Need in (p_0=0, 2]: position 2 ✓ → Yes ✓.

Sample 2 gave No ✓. 

Now implementation with two pointers:

ptr = 0 # current X value
Actually we need for each j the max r with t[r+1] ≤ j+1, r in [0, N-1]. Note r = 0 might not satisfy if t[1] > j+1. Let's handle: X_j = -1 if t[1] > j+1.

Two pointer: ptr = -1 initially meaning nothing found? Let's do:

ptr = 0
for j in range(M):
    while ptr + 1 <= N - 1 and t[ptr + 2] <= j + 1:
        ptr += 1
    # now check t[ptr+1] <= j+1; if not, then X_j = -1 (no valid r)
    ...

Hmm, since t is non-decreasing, once t[ptr+2] > j+1 we stop. But we need t[ptr+1] ≤ j+1 to be valid. Let's start ptr = 0 and advance while possible. But if t[1] > j+1, then ptr = 0 is invalid → X_j = -1 → skip (no occurrence check). Since j+1 increases with j, and t[1] is fixed, once j+1 ≥ t[1] we're fine.

Actually simpler: precompute the array T = [t[1], t[2], ..., t[N]] (indices r+1 for r = 0..N-1), which is non-decreasing. Then X_j = (bisect_right(T, j+1) - 1) using bisect on non-decreasing list: bisect_right(T, j+1) gives the number of elements ≤ j+1, so X_j = count - 1. That's O(log N) per j → O(M log N) total. Simpler and safe. Or two-pointer O(N+M). Let's just use bisect for simplicity: from bisect import bisect_right.

Then check: lst = pos[B[j]]; idx = bisect_right(lst, p_j); if idx < len(lst) and lst[idx] <= X_j → Yes.

Wait, but actually we can simplify: we need an occurrence in (p_j, X_j]. Since p_j < X_j? Not necessarily but fine.

Total complexity O((N+M) log N). Good.

Hmm, but hold on. Let me double-check the necessity/sufficiency argument once more in a tricky case. Consider A = [1, 1], B = [1, 1]. Greedy: p_0 = 0, p_1 = 1. Count = 1 (only one subsequence: positions 0,1). t: t[2] = M = 2. i=1: A[1]=1, B[t[2]-1]=B[1]=1 == → t[1] = 1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0]=0. t = [0,1,2].
j=0: X_0 = max r with t[r+1] ≤ 1: T = [t[1], t[2]] = [1, 2]; bisect_right(T, 1) = 1 → X_0 = 0. Occurrences of 1: [0,1]. Need occurrence in (0, 0]: none. j=1: X_1: bisect_right(T, 2) = 2 → X_1 = 1. Occurrences of B_1=1: [0,1]; idx = bisect_right([0,1], p_1=1) = 2 → idx == len → none. So No ✓. Correct: only one subsequence.

Another test: A = [1,1,1], B = [1,1]. Matches: C(3,2) = 3 ≥ 2 → Yes. t: t[3]=2. i=2: A[2]=1, B[1]=1 → t[2]=1. i=1: A[1]=1, B[t[2]-1]=B[0]=1 → t[1]=0. i=0: t[1]=0 <1 → t[0]=0. t=[0,0,1,2]. T = [t[1],t[2],t[3]] = [0,1,2]. j=0: bisect_right(T, 1) = 2 → X_0 = 1. p_0 = 0. occurrences of 1 in (0,1]: position 1 ✓ → Yes ✓.

Another: A = [1,2,3], B = [1,2]: 1 match. Greedy p_0=0, p_1=1. t: t[3]=2. i=2: A[2]=3, B[1]=2 ≠ → t[2]=2. i=1: A[1]=2, B[t[2]-1]=B[1]=2 == → t[1] = 1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0]=0. T=[t[1],t[2],t[3]]=[1,2,2]. j=0: bisect_right(T,1)=1 → X_0=0. occurrences of 1 in (0,0]: none. j=1: bisect_right(T,2)=3 → X_1=2. occurrences of 2: [1]. idx = bisect_right([1], p_1=1) = 1 = len → none. No ✓.

Another test with divergence at a middle index: A = [1,2,2,3], B = [1,2,3]. Matches: positions (0,1,3) and (0,2,3) → 2 matches → Yes. t: t[4] = 3. i=3: A[3]=3, B[t[4]-1]=B[2]=3 == → t[3] = 2. i=2: A[2]=2, B[t[3]-1]=B[1]=2 == → t[2] = 1. i=1: A[1]=2, B[t[2]-1]=B[0]=1 ≠ → t[1]=1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0] = 0. t = [0,1,1,2,3]. T = [t[1],t[2],t[3],t[4]] = [1,1,2,3]. Greedy: p_0=0, p_1=1, p_2=3. j=0: bisect_right(T, 1) = 2 → X_0 = 1. occurrences of 1 = [0]; need in (0,1]: none. j=1: bisect_right(T,2) = 3 → X_1 = 2. p_1 = 1; occurrences of 2 = [1,2]; idx = bisect_right([1,2], 1) = 1 → lst[1] = 2 ≤ 2 ✓ → Yes ✓.

The algorithm works.

Now let's also double check a case where greedy succeeds but there's a subtlety with the last element and the prefix. A = [1, 2, 1], B = [2, 1]? greedy: p_0 = 1 (A[1]=2), p_1 = 2. Count = 1 → No. t: t[3]=2. i=2: A[2]=1, B[t[3]-1] = B[1] = 1 == → t[2] = 1. i=1: A[1]=2, B[t[2]-1] = B[0] = 2 == → t[1] = 0. i=0: A[0]=1, t[1] = 0 < 1 → t[0] = 0. t = [0,0,1,2]. T = [t[1],t[2],t[3]] = [0,1,2]. j=0: bisect_right(T, 1) = 2 → X_0 = 1. p_0 = 1. occurrences of 2 = [1]; idx = bisect_right([1],1) = 1 = len → none. j=1: bisect_right(T,2)=3 → X_1 = 2. p_1 = 2. occurrences of 1 = [0, 2]; idx = bisect_right([0,2], 2) = 2 = len → none. → No ✓.

Another: A = [2, 1, 1], B = [2,1]. Matches: (0,1), (0,2) → 2 → Yes. t: t[3]=2. i=2: A[2]=1, B[1]=1 == → t[2]=1. i=1: A[1]=1, B[t[2]-1]=B[0]=2 ≠ → t[1]=1. i=0: A[0]=2, B[t[1]-1]=B[0]=2 == → t[0]=0. t=[0,1,1,2]. T = [t[1],t[2],t[3]] = [1,1,2]. Greedy: p_0=0, p_1=1. j=0: bisect_right(T,1)=2 → X_0=1. occurrences of 2=[0]; in (0,1]? none. j=1: bisect_right(T,2)=3 → X_1=2. p_1=1; occurrences of 1 = [1,2]; idx = bisect_right([1,2],1)=1 → lst[1]=2 ≤ 2 ✓ → Yes ✓.

Great.

Edge case: M = N. Then greedy match uses all of A; count = 1 always if greedy succeeds (since it must be exactly A = B). Let's check algorithm: if A == B exactly, greedy succeeds with p_j = j. t: t[N] = M = N. For i = N-1: t[i+1] = N ≥ 1 and A[N-1] == B[N-1] → t[N-1] = N-1. etc. t[i] = i. T = [t[1..N]] = [1,2,...,N]. j: X_j = bisect_right(T, j+1) - 1 = (j+1) - 1 = j. p_j = j. occurrences of B_j in (j, j]: none (positions strictly greater than j, need ≤ j → none). So No ✓.

Edge case: values in B not in A → greedy fails → No.

Now let's also consider potential subtlety: what if M > ... fine.

Implementation of reading input: The input format: first line "N M", second line A, third line B. Use sys.stdin.buffer.read().split().

Let me write the code:

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2+n]      # keep as bytes for comparison? need mapping
    B = data[2+n:2+n+m]
    # Convert to ints
    A = list(map(int, A))
    B = list(map(int, B))
    
    # positions
    pos = {}
    for i, a in enumerate(A):
        if a in pos:
            pos[a].append(i)
        else:
            pos[a] = [i]
    
    # greedy
    prev = -1
    P = [0]*m
    for j in range(m):
        lst = pos.get(B[j])
        if lst is None:
            print("No"); return
        idx = bisect_right(lst, prev)
        if idx == len(lst):
            print("No"); return
        prev = lst[idx]
        P[j] = prev
    
    # t array (0-indexed): t[i] for i in 0..n
    t = [0]*(n+1)
    t[n] = m
    for i in range(n-1, -1, -1):
        ti = t[i+1]
        if ti >= 1 and A[i] == B[ti-1]:
            t[i] = ti - 1
        else:
            t[i] = ti
    
    # T for r = 0..n-1: T[r] = t[r+1], non-decreasing
    T = t[1:]  # length n
    # X_j = bisect_right(T, j+1) - 1
    ans = "No"
    for j in range(m):
        X = bisect_right(T, j+1) - 1
        lst = pos[B[j]]
        idx = bisect_right(lst, P[j])
        if idx < len(lst) and lst[idx] <= X:
            ans = "Yes"; break
    print(ans)

main()
```

Wait: T = t[1:] has length n (indices 0..n-1 correspond to t[1..n]) and is non-decreasing since t[i] ≤ t[i+1]. Yes.

Check monotonicity: t[i] = t[i+1] or t[i+1]-1, so t[i] ≤ t[i+1] ✓.

Hmm, but one concern: bisect requires non-decreasing — yes.

Let me double-check the greedy with pos lists: bisect_right(lst, prev) finds the first position > prev ✓.

Complexity fine.

Let me also consider: is the condition truly complete? Let me think about one more tricky scenario: A = [1, 2, 1, 2, 1], B = [1, 2, 1]. Count: choose positions i<j<k with A=1,2,1: Let's enumerate: positions of 1: 0,2,4; of 2: 1,3. Matches: (0,1,2), (0,1,4), (0,3,4), (2,3,4) → 4 ≥ 2 → Yes.
t: t[5] = 3. i=4: A[4]=1, B[t[5]-1]=B[2]=1 == → t[4]=2. i=3: A[3]=2, B[t[4]-1]=B[1]=2 == → t[3]=1. i=2: A[2]=1, B[t[3]-1]=B[0]=1 == → t[2]=0. i=1: A[1]=2, t[2]=0 → t[1]=0. i=0: t[1]=0 → t[0]=0.
t = [0,0,0,1,2,3]. T = t[1:] = [0,0,1,2,3].
Greedy: p_0 = 0, p_1 = 1, p_2 = 2.
j=0: X = bisect_right(T, 1) - 1. T = [0,0,1,2,3]: elements ≤ 1: 0,0,1 → count 3 → X = 2. occurrences of 1 = [0,2,4]; idx = bisect_right([0,2,4], 0) = 1 → lst[1] = 2 ≤ 2 ✓ → Yes ✓.

Another: A = [1,2,3,4], B = [2,3]: count 1 → No. t: t[4]=2. i=3: A[3]=4, B[1]=3 ≠ → t[3]=2. i=2: A[2]=3, B[t[3]-1]=B[1]=3 == → t[2]=1. i=1: A[1]=2, B[t[2]-1]=B[0]=2 == → t[1]=0. i=0: A[0]=1, B[t[1]-1]=B[-1]=4 ≠ → t[0]=0. Hmm careful: t[1] = 0, so condition ti >= 1 fails → t[0] = t[1] = 0 ✓.
t = [0,0,1,2,2]. T = [0,1,2,2]. Greedy: p_0 = 1, p_1 = 2. j=0: X = bisect_right([0,1,2,2], 1) - 1 = (2) - 1 = 1. occurrences of 2 = [1]; idx = bisect_right([1], 1) = 1 = len → none. j=1: X = bisect_right(T,2)-1 = 4-1 = 3. occurrences of 3 = [2]; idx = bisect_right([2], 2) = 1 = len → none. → No ✓.

Now performance: n, m up to 2e5. The loops are simple; should be fine in Python (maybe ~0.5s). Reading with map(int, ...) for 4e5 numbers is fine.

One concern: the greedy loop uses bisect per element — 2e5 * log — fine.

Alternatively, optimize greedy with a pointer per value using dict of lists and index — but bisect is fine.

Let me also handle potential edge: input might have all numbers on arbitrary lines; reading all tokens handles it.

Let me finalize. Also, maybe avoid building pos for all values (memory fine).

One more consideration on correctness of the t recurrence when ti >= 1 and A[i] == B[ti-1]: note ti - 1 could be up to m-1 ✓ and when ti = m+... ti ≤ m always (t[n] = m, and decreasing). So ti - 1 ≤ m-1 ✓.

Also note t values range [0, m].

Let me also double check that "B[j..m-1] ⊆ A[i..n-1] iff j ≥ t[i]". By definition t[i] = min{j : B[j..m-1] not subsequence of A[i..n-1]} with t = m meaning all j ≤ m are subsequences (j=m empty). Since matchability is monotone increasing in j (larger j = shorter suffix = easier), the set of matchable j is [t[i], m]. ✓.

Proof of recurrence: t[i] vs t[i+1]. Claim t[i] = t[i+1] - 1 if A[i] == B[t[i+1]-1] and t[i+1] ≥ 1, else t[i] = t[i+1].
- If A[i] == B[t[i+1]-1]: then B[t[i+1]-1..m-1] = B[t[i+1]-1] + B[t[i+1]..m-1], and B[t[i+1]..m-1] ⊆ A[i+1..n-1] (since t[i+1] ≥ that min non-matchable → B[t[i+1]..m-1] is matchable in A[i+1..n-1]). So B[t[i+1]-1..m-1] ⊆ A[i..n-1] → t[i] ≤ t[i+1]-1. Also t[i] ≥ t[i+1]-1 since B[j..] for j < t[i+1]-1 : is it matchable in A[i..n-1]? If it were, then using A[i] for B[j], we'd get B[j+1..m-1] ⊆ A[i+1..n-1] with j+1 ≤ t[i+1]-2 < t[i+1], contradicting t[i+1] minimal. If not using A[i], also contradiction. So t[i] = t[i+1]-1 ✓.
- If A[i] != B[t[i+1]-1]: then B[t[i+1]-1..m-1] ⊆ A[i..n-1] requires using A[i] (since without it, not matchable), so A[i] = B[t[i+1]-1], contradiction. So t[i] ≥ t[i+1]; and t[i] ≤ t[i+1] always → equal ✓.

Wait, one subtlety: if A[i] != B[t[i+1]-1], could t[i] < t[i+1]-1 still? We showed for j < t[i+1]-1, B[j..m-1] not matchable in A[i..n-1]. So t[i] = min non-matchable ≥ t[i+1]. And t[i] ≤ t[i+1] since A[i..n-1] ⊇ A[i+1..n-1] → anything matchable there is matchable here → min non-matchable in A[i..] is ≤ that in A[i+1..]. So t[i] = t[i+1] ✓.

Great.

Now, hmm, wait. I want to double check the claim "t[i] ≤ t[i+1]" is used for bisect on T being non-decreasing — T[r] = t[r+1] for r = 0..n-1, i.e., t[1] ≤ t[2] ≤ ... ≤ t[n]. ✓ non-decreasing.

Now, final code. Let me also consider using arrays for speed. I think it's fine.

Let me write final solution:

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))
    
    pos = {}
    for i in range(n):
        a = A[i]
        if a in pos:
            pos[a].append(i)
        else:
            pos[a] = [i]
    
    prev = -1
    ok = True
    P = [0]*m
    for j in range(m):
        lst = pos.get(B[j])
        if lst is None:
            ok = False
            break
        idx = bisect_right(lst, prev)
        if idx == len(lst):
            ok = False
            break
        prev = lst[idx]
        P[j] = prev
    if not ok:
        sys.stdout.write("No\n")
        return
    
    t = [0]*(n+1)
    t[n] = m
    for i in range(n-1, -1, -1):
        ti = t[i+1]
        if ti and A[i] == B[ti-1]:
            t[i] = ti - 1
        else:
            t[i] = ti
    
    T = t[1:]
    res = "No"
    for j in range(m):
        X = bisect_right(T, j+1) - 1
        lst = pos[B[j]]
        idx = bisect_right(lst, P[j])
        if idx < len(lst) and lst[idx] <= X:
            res = "Yes"
            break
    sys.stdout.write(res + "\n")

main()
```

Small optimization: build pos using a loop; fine.

Hmm, one thing: what if n given but data length mismatches? Trust input.

Let me also consider a potential issue: what if the greedy fails but count could still be ≥ 2? No—if greedy fails, count = 0.

I think we're done. Let me consider an alternative simpler check to be extra safe, maybe I can also verify with a brute-force mental test on a random-ish case.

Test: A = [2,1,2,1], B = [1,2]. Matches: (1,2), (1,3), (3,... A[?]=2 after 3: no, A[2]=2 is before 3). Let's enumerate: 1's at positions 1,3; 2's at 0,2. Matches with i<j, A[i]=1, A[j]=2: (1,2). (3, ...) none. So count = 1 → No.
Greedy: p_0 = 1, p_1 = 2. 
t: t[4] = 2. i=3: A[3]=1, B[t[4]-1]=B[1]=2 ≠ → t[3]=2. i=2: A[2]=2, B[t[3]-1]=B[1]=2 == → t[2] = 1. i=1: A[1]=1, B[t[2]-1]=B[0]=1 == → t[1]=0. i=0: A[0]=2, B[t[1]-1]=B[-1]=B[m-1]=B[1]=2 == → hmm, t[1] = 0, so condition `if ti` is False (ti=0) → t[0] = t[1] = 0. Good, the guard handles it.
t = [0,0,1,2,2]. T = t[1:] = [0,1,2,2] (for r=0..3: t[1]=0,t[2]=1,t[3]=2,t[4]=2) ✓ non-decreasing.
j=0: X = bisect_right([0,1,2,2], 1) - 1 = 2 - 1 = 1. occurrences of 1 = [1,3]. idx = bisect_right([1,3], P[0]=1) = 1 → lst[1] = 3 > X=1 → fail. j=1: X = bisect_right(T, 2) - 1 = 4-1 = 3. occurrences of 2 = [0,2]; idx = bisect_right([0,2], P[1]=2) = 2 = len → fail. → No ✓.

Another test where the count is ≥2 due to a later occurrence needing a valid completion check: A = [1, 2, 2, 1, 3], B = [1, 2, 3]? Matches: (0,1,4), (0,2,4) → 2 → Yes. Also (3,...)? A[3]=1, then 2 after 3? no. So 2 matches.
t: t[5] = 3. i=4: A[4]=3, B[2]=3 == → t[4]=2. i=3: A[3]=1, B[t[4]-1]=B[1]=2 ≠ → t[3]=2. i=2: A[2]=2, B[t[3]-1]=B[1]=2 == → t[2]=1. i=1: A[1]=2, B[t[2]-1]=B[0]=1 ≠ → t[1]=1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0]=0.
t = [0,1,1,2,2,3]. T = [1,1,2,2,3] (t[1..5]).
Greedy: p_0 = 0, p_1 = 1, p_2 = 4.
j=0: X = bisect_right(T,1)-1 = 2-1 = 1. occurrences of 1 = [0,3]; idx = bisect_right([0,3],0)=1 → lst[1]=3 > 1 → fail. j=1: X = bisect_right(T,2)-1 = 4-1 = 3. occurrences of 2 = [1,2]; idx = bisect_right([1,2],1) = 1 → lst[1] = 2 ≤ 3 ✓ → Yes ✓.

Now a case where a later occurrence exists but completion fails: A = [1, 2, 1], B = [1, 2, 1]? Hmm, matches: (0,1,2) → 1. Greedy p = [0,1,2]. t: t[3]=3. i=2: A[2]=1, B[2]=1 == → t[2]=2. i=1: A[1]=2, B[t[2]-1]=B[1]=2 == → t[1]=1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0]=0. t=[0,1,2,3]. T=[1,2,3]. j=0: X = bisect_right([1,2,3],1)-1 = 1-1 = 0. occurrences of 1 = [0,2]; idx = bisect_right([0,2],0)=1 → lst[1]=2 > 0 fail. j=1: X = bisect_right(T,2)-1 = 2-1 = 1. occurrences of 2 = [1]; idx = bisect_right([1],1)=1=len fail. j=2: X = bisect_right(T,3)-1 = 3-1=2. occurrences of 1 = [0,2]; idx = bisect_right([0,2], 2) = 2 = len fail. → No ✓.

Another case where a later occurrence exists but completion fails (to test X logic): A = [1, 2, 3, 2], B = [1, 2, 3]. Matches: (0,1,2) only, since (0,3, ...) 3 after 3? no. So count = 1 → No.
t: t[4] = 3. i=3: A[3]=2, B[t[4]-1]=B[2]=3 ≠ → t[3]=3. i=2: A[2]=3, B[t[3]-1]=B[2]=3 == → t[2]=2. i=1: A[1]=2, B[t[2]-1]=B[1]=2 == → t[1]=1. i=0: A[0]=1, B[t[1]-1]=B[0]=1 == → t[0]=0.
t = [0,1,2,3,3]. T = [1,2,3,3].
Greedy: p_0=0, p_1=1, p_2=2.
j=0: X = bisect_right(T,1)-1 = 1-1 = 0. occurrences of 1 = [0]; idx = bisect_right([0],0)=1=len fail. j=1: X = bisect_right(T,2)-1 = 2-1 = 1. occurrences of 2 = [1,3]; idx = bisect_right([1,3],1)=1 → lst[1]=3 > X=1 → fail ✓ (correct, since using position 3 for B_1=2 leaves no room for 3). j=2: X = bisect_right(T,3)-1 = 4-1 = 3. occurrences of 3 = [2]; idx = bisect_right([2],2)=1=len fail. → No ✓. 

The X logic correctly prevented a false Yes.

I'm confident. Final code.

One more perf thought: building pos dict with `if a in pos` for 2e5 items — fine.

Also for memory: fine.

Final answer.
</thinking>

Looking at this problem, I need to decide whether the number of subsequences of `A` matching `B` is ≥ 2.

**Key idea:**
1. First check if a match exists at all — use the *greedy (earliest)* match `p_1 < p_2 < ... < p_M` (first occurrence of `B_1`, then first occurrence of `B_2` after it, etc.). If greedy fails, answer is `No`.
2. Greedy gives the componentwise minimal match: for any match `q`, `q_j ≥ p_j`.
3. If two distinct matches exist, let `j` be the first index where they differ, say positions `q_j < r_j`. Either `q_j > p_j` or `r_j > p_j`. In both cases there is an occurrence `r` of `B_j` with `r > p_j` such that `B[j+1..M]` is a subsequence of `A[r+1..N]` (it's matched by the tail of that match). Conversely, such an `r` gives a match different from greedy.
4. So: **answer is Yes iff there exists `j` and an occurrence `r` of `B_j` with `p_j < r ≤ X_j`,** where `X_j = max{ r : B[j+1..M] ⊆ A[r+1..N] }`.

To get `X_j`: compute `t[i]` = smallest `j` such that `B[j..M-1]` is **not** a subsequence of `A[i..N-1]` (`t[n]=m`, and `t[i] = t[i+1]-1` if `A[i]==B[t[i+1]-1]`, else `t[i+1]`). Then `t` is non‑decreasing, and `B[j+1..M-1] ⊆ A[r+1..N-1] ⟺ t[r+1] ≤ j+1`, so `X_j` is found by binary search (or two pointers). Occurrences are found with per-value sorted position lists + binary search. Total `O((N+M) log N)`.

Verified against all three samples and several hand-built tricky cases (e.g. `A=[1,2,3,2], B=[1,2,3]` → `No`, since the later `2` can't be completed).

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    # positions of each value in A (sorted increasingly)
    pos = {}
    for i in range(n):
        a = A[i]
        if a in pos:
            pos[a].append(i)
        else:
            pos[a] = [i]

    # greedy earliest match
    prev = -1
    ok = True
    P = [0] * m
    for j in range(m):
        lst = pos.get(B[j])
        if lst is None:
            ok = False
            break
        idx = bisect_right(lst, prev)
        if idx == len(lst):
            ok = False
            break
        prev = lst[idx]
        P[j] = prev
    if not ok:
        sys.stdout.write("No\n")
        return

    # t[i] = smallest j such that B[j..m-1] is NOT a subsequence of A[i..n-1]
    t = [0] * (n + 1)
    t[n] = m
    for i in range(n - 1, -1, -1):
        ti = t[i + 1]
        if ti and A[i] == B[ti - 1]:
            t[i] = ti - 1
        else:
            t[i] = ti

    # T[r] = t[r+1] for r = 0..n-1, non-decreasing
    T = t[1:]

    res = "No"
    for j in range(m):
        # X = max r such that B[j+1..m-1] is subsequence of A[r+1..n-1]
        X = bisect_right(T, j + 1) - 1
        lst = pos[B[j]]
        idx = bisect_right(lst, P[j])
        if idx < len(lst) and lst[idx] <= X:
            res = "Yes"
            break

    sys.stdout.write(res + "\n")

main()
```