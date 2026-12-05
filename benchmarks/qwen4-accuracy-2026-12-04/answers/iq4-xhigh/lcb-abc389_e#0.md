<thinking>
Greedy: sort P ascending, buy greedily one unit at a time — marginal cost of the (k+1)-th unit of product i is ((k+1)^2 - k^2) P_i = (2k+1) P_i. Greedy: repeatedly take the smallest marginal cost. Use a heap.

Total units up to... M ≤ 10^18, P ≥ 1, so total units could be up to about... the answer for N=1, P=1, M=10^18 is about sqrt(10^18) = 10^9. Hmm, that's too many iterations for a heap approach.

Better: binary search on the answer. For a given total T, minimal cost: distribute T units among products optimally. Given T, minimize sum k_i^2 P_i subject to sum k_i = T. Use a Lagrangian/binary search on the marginal threshold: for threshold λ, each product buys k_i = max(0, floor((λ - P_i)/(2 P_i)))... let's derive.

Actually the marginal cost of buying unit number j (1-indexed) for product i is (2j-1) P_i. We want to pick T smallest marginal costs. For a threshold λ, product i buys k_i = number of j with (2j-1) P_i < λ → j < (λ/P_i + 1)/2 → k_i = ceil(λ/(2P_i) - 1/2)... let's compute: (2j-1)P_i < λ ⟺ 2j-1 < λ/P_i ⟺ j < (λ/P_i + 1)/2. Number of positive integers j satisfying that: k_i = ceil((λ/P_i + 1)/2) - 1 = floor((λ/P_i + 1 - 1)/2)... careful.

Let x = λ/P_i. j < (x+1)/2. Max integer j is ceil((x+1)/2) - 1. Count = max(0, ceil((x+1)/2)-1).

Hmm, easier: k_i = number of j≥1 with (2j-1)P_i < λ. Then total cost = sum k_i^2 P_i, and we can binary search on λ (as rational) — but easier approach: binary search on T, and for each T compute min cost via binary search on a real λ, but floating point issues.

Alternative standard approach: binary search over answer T. Then for min cost with T units, the optimal allocation: we can binary search on integer threshold... Actually a common approach: think of it as: choose counts k_i summing to T minimizing sum k_i^2 P_i. Lagrangian: minimize k_i^2 P_i - λ k_i → k_i ≈ λ/(2P_i). Binary search over λ being half-integers? The optimal λ is such that all k_i determined by comparing marginal costs.

Alternative simpler approach: note the answer T satisfies: cost of T units minimum. Actually there's a neat approach: binary search on answer T; for computing min cost, binary search on integer q such that... Hmm.

Let's think differently. The set of chosen marginal costs: we pick T smallest among all {(2j-1)P_i}. Equivalent: for a threshold value v, count of marginals < v = sum_i max(0, ceil((v/P_i + 1)/2) - 1)... Let's define for product i, the marginals are P_i, 3P_i, 5P_i, .... Number of marginals strictly less than v: largest k with (2k-1)P_i < v, i.e., k < (v/P_i + 1)/2, so k = ceil((v/P_i+1)/2) - 1 = floor((v/P_i - 1)/2) if... let's just use k = floor((v-1)/(2P_i))? Check: (2k-1)P_i < v ⟺ (2k-1) ≤ ceil(v/P_i)-1... Since integers: (2k-1)P_i ≤ v-1 ⟺ 2k-1 ≤ floor((v-1)/P_i) ⟺ k ≤ (floor((v-1)/P_i)+1)/2 ⟺ k ≤ floor((floor((v-1)/P_i)+1)/2). So count_i(v) = floor((floor((v-1)/P_i)+1)/2).

So we want to pick T marginals. Binary search on answer T: minimal total cost of T smallest marginals. We need this cost ≤ M.

Approach: binary search on threshold v (integer). For a given v, let C(v) = sum_i count_i(v) (number of marginals < v) and S(v) = sum_i P_i * k_i^2 where k_i = count_i(v) (cost of those marginals, since sum over j of (2j-1) P_i = k_i^2 P_i). Then C(v) is non-decreasing in v. Find the largest v with C(v) ≤ T? Hmm, need care with ties.

Let's define: find the minimal v such that C(v) ≥ T. Then all marginals < v are taken; count of them is C(v), cost S(v). We take T - C(v) more marginals equal to v... hmm, marginals equal exactly to v: number of products i such that v is a marginal for i, i.e., (v-1)/P_i... v = (2j-1)P_i.

Alternatively: binary search T directly and compute min cost with a different method.

Actually simpler: note that the answer is at most ~sqrt(M / minP) ≈ 10^9 for M=10^18 and P=1. Hmm, but with N=2e5 products, buying 1 unit each from all costs at most... Let's think: total answer could be large. With N=1, P=1, M=10^18: answer T with T^2 ≤ 10^18 → T = 10^9. So heap simulation of 10^9 steps is too slow in Python. So binary search needed.

Binary search on T (answer), check feasibility: min cost of T units ≤ M.

Min cost of T units: use the threshold approach with integer search on v. Let me define function: given T, find minimal cost.

We want the T smallest marginals. Marginals are values (2j-1)P_i. Sort implicitly. Let's binary search over v in range [1, max marginal needed]. The needed v: at most... if we need T units, the threshold v satisfies roughly v ≈ ... With one product P=1: marginals 1,3,5,...; T=10^9 → v ~ 2*10^9. Max v needed ~ 2*sqrt(M)+something? Since the T-th smallest marginal value v satisfies: total cost of marginals < v is at most... Hmm, the cost sum of chosen marginals = M-ish bound: the T smallest marginals have total cost ≤ M for feasible T, and each of the last ones... Anyway, v can be bounded by searching up to 2*10^9 + 10 safely (since P_i ≤ 2e9, the first marginal for any product is P_i ≤ 2e9, so we never need more than N marginals... well, if T ≤ N we take one from each: max v = 2e9). Actually v bound: we need at most T marginals; if T ≥ N, we take at least... hmm. Just bound v by 4*10^9 + 10 or compute properly.

But careful: with ties, the binary search "minimal v with C(v) ≥ T" then we take all marginals < v (count C(v) < T... wait C(v) ≥ T and C(v') < T for all v' < v; C(v) might exceed T due to ties). Let u = largest v with C(v) < T... Hmm let's define differently: Let C(v) = number of marginals strictly less than v. C is non-decreasing. Let v* = min{v : C(v) ≥ T}. Then marginals < v* number C(v*) ≥ T. Hmm, we need cost.

Let's define instead: v* = min{v : C(v+1) ≥ T} = min{v: number of marginals ≤ v ≥ T}. Then marginals ≤ v* - 1... Let A = set of marginals < v*, count C = C(v*) ≥ T. Hmm this is getting confusing. Let's do:

Define f(v) = number of marginals ≤ v = sum_i floor((floor(v/P_i)+1)/2) (from (2k-1)P_i ≤ v ⟺ k ≤ (floor(v/P_i)+1)/2).

Let V = min{v : f(v) ≥ T}. Then set B = all marginals ≤ V-1, with count f(V-1) = c ≤ T-1... actually c < T (since f(V-1) < T by minimality). And marginals equal to V: number = f(V) - f(V-1) ≥ T - c ≥ 1. We take all c marginals ≤ V-1 (cost S(V-1)) plus (T - c) marginals equal to V, each contributing cost V. Total cost = S(V-1) + (T-c)*V.

Is that the minimum cost? Yes, since greedy: take the smallest T marginals; ties broken arbitrarily; cost is the same.

So: binary search V over integers in [1, hi]. Compute S(v) and f(v) for each candidate — that's O(N) per evaluation, and binary search over v in [1, 4e9] ~ 32 iterations → 32 * 2e5 = 6.4e6 operations for the inner check. But we also need outer binary search on T (30 iterations), each requiring inner binary search on v (32 iterations) → 960 * N = 2e8 operations in Python. Too slow.

Alternative: binary search on the threshold λ only once? Think: The answer T* = max{sum k_i} such that min cost ≤ M. Note monotonic: min cost of T units is non-decreasing in T.

Better approach: single binary search over a continuous parameter λ, and directly compute both the number of units and cost. For a threshold λ (a marginal value cutoff), take all marginals < λ: total units U(λ) = sum_i max k_i where (2k-1)P_i < λ, cost C(λ) = sum_i P_i k_i^2. Both are monotone non-decreasing in λ. We want the maximum T with min cost ≤ M. The min cost of T units equals C(λ) for appropriate λ. Specifically, find λ such that... The answer: max over λ with U(λ) units costing C(λ) ≤ M — but we could take only part of the marginals equal to λ-1 boundary... Hmm.

Actually let's think: answer = max{T : mincost(T) ≤ M}. Equivalently, consider all possible "greedy prefixes": the min cost of T units for T = U(λ) is exactly C(λ) when λ chosen as a value where f(λ-1)... Let's parametrize: for each λ, take all marginals < λ: that's a valid prefix (a set of smallest marginals) of size U(λ), cost C(λ). Any prefix set of marginals with a given size has minimum cost = choose the smallest ones. So the min cost of T units = C(λ) where λ = (T-th smallest marginal)+... hmm. For a given T, mincost(T) = C(λ_T) if T = U(λ_T) for some λ_T (which holds if we take λ_T = (T-th smallest marginal + 1)), plus partial for ties... no: if we set λ = m_T + 1 where m_T is the T-th smallest marginal value, then U(λ) = #{marginals ≤ m_T} ≥ T, which may be > T. Then C(λ) > mincost(T). So we'd need partial.

OK, but here's a cleaner approach: we want max T with mincost(T) ≤ M. Since mincost is convex-ish in T? mincost(T) as function of T: the increments are the sorted marginals, which are non-decreasing. So mincost is convex. Therefore, we can binary search on λ over integers: find the largest λ such that C(λ) ≤ M and ... hmm, but we need to handle the marginal value at the boundary.

Let's define: find the largest value λ such that C(λ) ≤ M where C(λ) = cost of all marginals < λ. Then U = U(λ) is feasible (cost ≤ M), and we want to possibly add more: the next marginals are those equal to λ (marginals ≥ λ; since λ is maximal with C(λ) ≤ M, we have C(λ+1) > M). The remaining budget is M - C(λ). The next marginals all have value... wait, marginals ≥ λ: the smallest ones are equal to λ? No — C(λ) counts marginals < λ, so the next marginals are ≥ λ; there is at least one equal to λ (since C(λ+1) counts marginals ≤ λ > ... hmm, not necessarily: if C(λ) ≤ M < C(λ+1), there exist marginals in [λ, λ]. Since C(λ+1) - C(λ) = #{marginals = λ}... wait C(λ+1) = #{marginals < λ+1} = #{marginals ≤ λ} = C(λ) + #{marginals = λ}. If C(λ+1) > M ≥ C(λ), then #{marginals = λ} > 0. Yes.

So after taking all marginals < λ, remaining budget R = M - C(λ), each remaining candidate marginal costs exactly λ (value λ). Number we can add: floor(R / λ). But careful — we should add only as many as needed... Actually since we maximize units, add floor(R/λ) more units (each costs λ). But wait, is it always optimal to add them? Adding more units only increases cost, but we're maximizing units, so yes, add them if budget allows. But careful: adding units of the same value λ but potentially there might be a cheaper option? No — marginals sorted ascending, all remaining ≥ λ, so cheapest is λ. But note: some products may have multiple marginals equal to λ? No: for product i, marginals are (2j-1)P_i which are distinct. So each product contributes at most one marginal equal to λ. Anyway, the count is fine.

Hmm, but also we need to double check the greedy is optimal: The min cost of T units is the sum of T smallest marginals (this is a standard result: since cost function k^2 P is convex in k, greedy marginal selection is optimal). Yes.

So the algorithm:
1. Binary search λ over integers in [1, hi] to find largest λ with C(λ) ≤ M. Then answer = U(λ) + min(floor(R/λ), available count?) — hmm, actually floor(R/λ) but there might not be that many marginals equal to λ; but there are more marginals at higher values, and those cost more, so we'd need more precision. Let's reconsider: after using all marginals < λ, the remaining marginals are: those equal to λ (count c_λ), then those > λ. If floor(R/λ) ≤ c_λ, answer = U(λ) + floor(R/λ). Otherwise we'd need to handle next values — but wait, we chose λ as the largest with C(λ) ≤ M. Let's re-examine: C(λ) ≤ M < C(λ+1). Hmm, R = M - C(λ) < c_λ * λ. So floor(R/λ) ≤ c_λ - 1 < c_λ... let's check: R < c_λ * λ ⟹ R/λ < c_λ ⟹ floor(R/λ) ≤ c_λ - 1 (if R ≥ 0). So indeed floor(R/λ) < c_λ, so we never need to go beyond value λ.

Wait, R < c_λ * λ: from C(λ+1) = C(λ) + c_λ λ... no! C(λ+1) is a count of marginals, not a cost. Hmm, I conflated. C(λ) here — let me redefine clearly.

Let me define:
- cnt(v) = number of marginals ≤ v.
- cost(v) = sum of all marginals ≤ v (total cost).

Both non-decreasing in v.

Greedy: for a target T, min cost = sum of T smallest marginals.

We want max T with min cost ≤ M.

Binary search on v: find largest v such that cost(v) ≤ M. Call it v_max. Note cost(v) ≥ v * cnt(v)... hmm, all marginals ≤ v_max have value ≤ v_max, and cost(v_max) ≤ M < cost(v_max + 1). If cost(v_max+1) > M, then there's at least one marginal equal to v_max+1... wait cost(v_max+1) = cost(v_max) + (v_max+1)*cntMarg(v_max+1) where cntMarg is count of marginals exactly equal to v_max+1. Since cost(v_max+1) > M ≥ cost(v_max), we get cntMarg(v_max+1) ≥ 1. Hmm, but the marginals just above v_max might be greater than v_max+1 too (gaps).

So: take all marginals ≤ v_max: cost = cost(v_max) ≤ M, count = cnt(v_max). Remaining budget R = M - cost(v_max). Remaining marginals all have value > v_max. The cheapest remaining ones: we can afford floor(R / x) for various values... Since we might need to consider several values above v_max, hmm.

Alternative cleaner approach: Since all marginals ≤ v_max cost ≤ M in total and the answer T ≥ cnt(v_max), and the extra units we add cost at least v_max + 1 each. So the extra units e satisfy e ≤ R/(v_max+1). Hmm, but R could be large? R < (v_max+1) * cntMarg(v_max+1)? Not exactly... R = M - cost(v_max) < cost(v_max+1) - cost(v_max) = (v_max+1)*cntMarg(v_max+1). Hmm, that's not a bound on R alone unless cntMarg is 1. Actually R < cost(v_max+1) and cost(v_max+1) ≥ cost(v_max) + (v_max+1). Hmm, that doesn't bound R tightly.

Hmm, but actually the key insight: we can add extra units of value exactly v_max + 1 if they exist, up to cntMarg(v_max+1) of them, then v_max + 2, etc. But maybe better: do the binary search differently.

Alternative approach: binary search on the "marginal value" as a rational/real, using a parametric search that directly gives T and cost. Let's do binary search over integer v where we compute (cnt(v), cost(v)) and find the largest v with cost(v) ≤ M. Then compute the answer as cnt(v_max) + extra, where extra is computed by greedily adding marginals > v_max with values v_max+1, v_max+2, ... using floor(R / value) for each. How many values can we iterate over? Each iteration costs O(N). Hmm, could be many.

Let me think again about a bound. R = M - cost(v_max). Each added unit at value w > v_max costs w ≥ v_max+1. The number of extra units e: total cost of extras ≤ R. Also, the total cost mincost(T) where T = cnt(v_max) + e ≤ M.

Hmm, let's bound R: Since cost(v_max) ≤ M and cost(v_max+1) > M, and cost(v_max + 1) = cost(v_max) + (v_max+1)*m where m = #{marginals = v_max+1}. If m ≥ 1: R < (v_max+1)*m... no wait, that's wrong: cost(v_max+1) - cost(v_max) = (v_max+1)*m exactly (all marginals equal to v_max+1). And M < cost(v_max+1) means M - cost(v_max) < (v_max+1)*m, so R < (v_max+1)*m. Then extra units at value v_max+1: floor(R/(v_max+1)) ≤ m-1 < m. So we never need to go beyond value v_max+1!

Because: R < (v_max+1)*m ⟹ we can afford at most m-1 units at value v_max+1.

Wait but careful: is M < cost(v_max+1) guaranteed? Yes, by maximality of v_max (assuming v_max+1 is in the search range). Good.

So the algorithm:
- Binary search v_max over [0, hi] for largest v with cost(v) ≤ M. Note cost(0) = 0 ≤ M always.
- Then answer = cnt(v_max) + min(floor((M - cost(v_max)) / (v_max+1)), m) where m = #{marginals = v_max+1}. Actually floor(R/(v_max+1)) ≤ m-1 automatically as shown, so answer = cnt(v_max) + floor(R/(v_max+1)). But to be safe take min with m.

Hmm wait, but also need: those extra marginals at value v_max+1 must be "available" — yes, there are m of them, and we can take up to floor(R/(v_max+1)) ≤ m.

Hmm, but one subtlety: is it always correct that the greedy prefix is optimal, and that the max T with mincost(T) ≤ M equals cnt(v_max) + floor(R/(v_max+1))? Let's verify: T = cnt(v_max) gives cost = cost(v_max) ≤ M. ✓. T+1 gives cost = cost(v_max) + (v_max+1) which is > M? mincost(T+1) = cost(v_max) + (smallest marginal > v_max) = cost(v_max) + (v_max+1) if a marginal equals v_max+1 (m ≥ 1). Hmm, is the smallest marginal > v_max necessarily v_max+1? Not necessarily, but if m ≥ 1 then yes it's v_max+1. Do we know m ≥ 1? Not necessarily. If m = 0, then... R = M - cost(v_max) could still be positive, and we'd need to consider marginals above. Hmm. But then floor(R/(v_max+1)) might be > 0 but there may be no marginals at v_max+1. So my formula would overcount.

Hmm. Let's reconsider. Let me handle it more carefully: after v_max, we take greedily values w = v_max+1, v_max+2, ... while R ≥ w, adding floor(R/w) * cntMarg(w) units. But this could loop many times. However, we know: R < cost(v_max+1) - ... hmm. Let's bound R differently.

Note that each marginal ≤ v_max has value ≥ 1... Hmm. Let's think about the structure: For product i, marginals are P_i, 3P_i, 5P_i, .... Marginal values are odd multiples of P_i. If v_max is large (say ≥ 2e9), gaps... The issue is only for small v_max.

Alternative: choose the search space smartly. Let's think about it as: the answer T = cnt(v_max) + extra. Let's bound extra: extra units cost ≥ v_max+1 each, so extra ≤ R/(v_max+1). Also, R < cost(v_max + 1) - cost(v_max)?? No.

Hmm, let's reconsider. Actually, let's just do the direct approach: find the minimal-cost solution for a target T via binary search on v, and outer binary search on T. But we said that's slow (2e8 ops). Let's reconsider complexity: outer binary search on T: T ≤ ~1e9+2e5 → 30 iterations. Inner: binary search on v: v up to ~2e9*... For a given T, the threshold v: we need cnt(v) ≥ T; v could be large if P is large. Actually cnt(v) ≥ T requires... with N=2e5 products, T ≤ 1e9. v needed ≈ ? Each product i contributes about v/(2P_i) marginals ≤ v. Sum ≈ v/2 * sum(1/P_i). If all P_i = 2e9, N=2e5: sum(1/P_i) = 2e5/2e9 = 1e-4. So cnt(v) ≈ v * 1e-4/2 = v*5e-5. For cnt = 1e9, v = 2e13. Hmm, but then cost would be huge: cost = sum P_i k_i^2 ≈ 2e9 * (1e9/2e5)^2 = 2e9 * 2500 = 5e12 ≤ 1e18. Hmm OK so v could be large. So inner binary search up to ~1e14 → 47 iterations. Total 30*47 = 1410 evaluations each O(N) = 2e5 → 2.8e8 basic ops in Python — way too slow.

So better: single binary search over v (about 47-62 iterations), each O(N), computing cnt(v) and cost(v). Then handle the tail carefully.

Let me think about how to handle the tail robustly.

After finding v_max = largest v ≥ 0 with cost(v) ≤ M:
- U = cnt(v_max), R = M - cost(v_max).
- Now we want to add units with marginal values > v_max, greedily by value. The values are sparse. But note: R < cost(v_max + 1) = cost(v_max) + (v_max+1)*m_{v_max+1}. Hmm.

Let me think about the maximum possible number of "extra" units: each extra unit has value > v_max, so extra ≤ R / (v_max + 1). And R < (v_max+1) * m_{v_max+1} only if m_{v_max+1} ≥ 1... Actually R < cost(v_max+1) - cost(v_max) requires... no: R = M - cost(v_max) and M < cost(v_max+1). So R < cost(v_max+1) - cost(v_max) = (v_max+1)*m. That IS correct: R < (v_max+1) * m where m = m_{v_max+1}. So if m ≥ 1, then extra at value v_max+1 is at most floor(R/(v_max+1)) ≤ m - 1. So we only need to consider value v_max+1.

If m = 0: R < 0? No: R < (v_max+1)*0 = 0, contradiction with R ≥ 0. Wait: if m = 0 then cost(v_max+1) = cost(v_max) ≤ M, contradicting the maximality of v_max. So m ≥ 1 always.

So: extra = floor(R / (v_max + 1)), and it's guaranteed ≤ m - 1 < m, so those marginals exist.

So the answer = cnt(v_max) + floor((M - cost(v_max)) / (v_max + 1)).

Wait, need also to double check v_max exists and is finite: cost(v) → ∞ as v → ∞ (since at least one product with P_1 ≥ 1 gives marginals growing). We need an upper bound hi. Let's set hi = 2 * 10^9 + 10? Let's check: is cost(v_max) ≤ M guaranteed for some v within [0, hi]? We need to find v such that cost(v) ≤ M < cost(v+1). Upper bound: v_max ≤ ? Consider the greedy: T units cost at least... hmm. The smallest marginal overall for product 1 (min P) is P_min ≥ 1. For T units total, min cost ≥ ? If we buy T units, the cost ≥ ... Let's just bound: v_max ≤ max marginal needed. If T is the answer and T units are bought, the largest marginal used is at most... The cheapest marginal is P_min ≥ 1. Since cost of the T smallest marginals ≥ (value of T-th smallest marginal) * ... hmm.

Simplest: set hi = 2*10^9 + 10^9 or compute: The answer T satisfies: the T smallest marginals have sum ≤ M ≤ 1e18. The T-th smallest marginal value w satisfies: the T smallest marginals all have value ≤ w, so... hmm, sum of T smallest ≥ ? Each marginal ≤ w for products i with P_i ≤ w: count ≈ w/(2P_i) + ... Not straightforward.

Let's just bound: T-th smallest marginal ≤ ? Total cost = sum of T smallest marginals ≤ M. Also all T marginals ≤ the T-th value w. Hmm, that gives T ≤ ... no direct bound on w.

Alternative bound: consider T ≥ some value. Let's think: if w is the value of the T-th smallest marginal, then cnt(w-1) < T ≤ cnt(w), and cost(w-1) ≤ M. Now cost(w-1) ≥ ? For each product i, marginals ≤ w-1 include k_i = floor((floor((w-1)/P_i)+1)/2) with cost k_i^2 P_i. Roughly cost ≥ sum_i (w^2/(4P_i)) - something. Hmm.

Simplest safe approach: exponential search / just use hi = 4*10^18 (safe upper bound) with ~62 iterations of O(N) = 1.24e7 operations. That's fine in Python if we vectorize with numpy or write efficiently. Actually 62 * 2e5 = 1.24e7 iterations in pure Python ≈ maybe 5-10 seconds. Better to use numpy.

With numpy: for each v, compute floor((v//P) + 1) // 2 → k array, then cnt = k.sum(), cost = (k*k*P).sum(). Careful with overflow: k could be huge for small P and huge v. E.g., P=1, v = 4e18: k ≈ 2e18, k^2 ≈ 4e36 — overflow in int64! Need to handle.

So we need to bound v better to avoid overflow, or use Python ints / clip.

Let's bound v_max properly. cost(v) ≤ M ≤ 1e18. Note cost(v) ≥ P_min * cnt(v) * ... hmm. Let's think: the smallest marginal is P_min = p ≥ 1. If cnt(v) ≥ 1, then cost(v) ≥ v? Is that true? The marginals ≤ v sum to cost(v), and there's at least one marginal, the smallest being ≥ 1... Hmm, cost(v) ≥ v? Consider product with P=3: marginals 3, 9, 15,...; cost(10) = 3 + 9 = 12 ≥ 10 ✓. Consider P = 100: marginals 100, 300,...; cost(1000) = 100 + 300 + 500 + 700 + 900 = 2500 ≥ 1000 ✓. In general, for a single product with k marginals ≤ v, cost = k^2 P and v ≥ (2k-1)P so k^2 P ≥ k(2k-1)P/2 ≥ ... k^2 P vs v: v ≥ (2k-1)P, so k^2 P ≥ v * k^2/(2k-1) ≥ v * (for k≥1) k^2/(2k-1) ≥ 1 when k=1: 1/(1) = 1 ✓; k=2: 4/3 ✓; k ≥ 1: k^2/(2k-1) ≥ 1 always (since k^2 ≥ 2k-1). So cost(v) ≥ v for a single product. For multiple products, cost(v) = sum of individual costs ≥ ... hmm, sum_i k_i^2 P_i ≥ sum_i v_i where v_i is the largest marginal ≤ v for product i (0 if none) ≥ v if there's at least one marginal ≤ v... So cost(v) ≥ v whenever cnt(v) ≥ 1.

So cost(v) ≤ M ⟹ v ≤ M ≤ 1e18. So hi = 1e18 gives 60 iterations. With v up to 1e18 and P=1: k ≈ 5e17, k^2 = 2.5e35 → overflow.

Better: use a smarter bound. Note that cost(v) ≥ (number of marginals ≤ v) * 1 ... hmm. Let's find a tighter bound using the structure: cost(v) ≥ cnt(v) (each marginal ≥ 1). And cost(v) ≥ v. Also, cost(v) = sum_i k_i^2 P_i where sum k_i = cnt(v) ≈ v/2 * sum(1/P_i)...

Hmm, practical approach: bound the answer T first: T ≤ sqrt(M / P_min)? Since if you buy T units total, the min cost ≥ ... hmm: by Cauchy-Schwarz, sum k_i^2 P_i ≥ (sum k_i)^2 / sum(1/P_i) = T^2 / sum(1/P_i). So T ≤ sqrt(M * sum(1/P_i)). sum(1/P_i) ≤ N/1 = 2e5. So T ≤ sqrt(1e18 * 2e5) = sqrt(1e23) ≈ 3.16e11. Hmm. And the marginal value for that: v ≈ ? For a given T, threshold v ~ 2 * ... ugh.

Alternatively: use floats for the binary search bounds and exact integer arithmetic with clipping. Or use Python ints in the loop but that's slow (1.24e7 Python int ops... maybe 10s).

Let's think about a better bound on v_max. We know cost(v_max) ≤ M. Also cost(v) ≥ v. So v_max ≤ 1e18. But also, cnt(v_max) ≤ T_max. Hmm.

Better idea: Instead of binary searching over v (marginal value) globally, do binary search on a continuous parameter but represent it smartly. Alternatively, note the following: the answer T can be found by binary search on T with an inner computation, but we can make the inner computation fast.

Hmm, let's think about the structure differently. Let's define λ = the "marginal value" threshold. For a given real λ > 0, k_i(λ) = number of marginals < λ = floor((floor(λ-1 / P_i) + 1)/2)...

Alternative approach: binary search on x = λ/2 roughly, where k_i = max(0, floor(λ/(2P_i) - 1/2))... The optimum λ is one of the marginal values.

Alternatively, use the approach: binary search over T with mincost computed by a different method: mincost(T) = min over allocations. There's a neat way: binary search on the marginal threshold using the "Aliens trick"? Risky.

Let me reconsider: maybe the direct binary search on v with careful overflow handling is fine.

Plan: binary search v in [0, hi] where hi is chosen as a safe upper bound with no overflow issues. We need: k_i = floor((floor(v/P_i)+1)/2), and cost = sum k_i^2 P_i. To avoid overflow, we can clip: if k_i^2 * P_i > M (which means cost > M, so this v is infeasible), we can break early. With numpy we could compute with clipping but int64 overflow wraps.

Use object dtype? Slow. Use float first to filter? Or split computation.

Alternative: Since cost(v) ≥ v, and we need cost ≤ M ≤ 1e18, we can cap v at 1e18. To handle overflow, we can use a two-part approach: compute k_i, then compute k_i^2 with care: if k_i > 2e9 or so, then k_i^2 * P_i > (2e9)^2 * 1 = 4e18 > 1e18 ≥ M, so infeasible → return "too big". So in numpy: compute k = (v//P + 1)//2; mask = k > 3*10^9 (safe since (3e9)^2 = 9e18 > 1e18... need (k)^2*P > M; with k > 1e9, k^2 > 1e18 ≥ M for P ≥ 1 ✓). So if any k_i > 1e9, then cost > M → infeasible. Hmm, but is that a valid conclusion? k_i^2 * P_i ≥ k_i^2 > (1e9)^2 = 1e18 ≥ M. Yes, since M ≤ 1e18. So cost > M... careful: cost > 1e18 ≥ M means cost > M? cost > 1e18 and M ≤ 1e18, so cost > M ✓ (strictly, cost ≥ (1e9+1)^2 > 1e18 ≥ M). Good.

So: compute k array; if k.max() > 1e9 → infeasible (cost > M). Else k ≤ 1e9, k^2 ≤ 1e18, times P ≤ 2e9 → 2e27 overflow! Hmm. Need to also handle: sum k_i^2 P_i. If any k_i^2 * P_i > M then infeasible. So check: k^2 could be up to 1e18 and P up to 2e9. So we need per-element check before multiply.

Approach: compute k, then compute t = k.astype(float)*k*P as float to detect large values? Floating error issues but for feasibility detection with a threshold it's fine if we use a conservative threshold.

Alternative cleaner approach: reduce the search bound for v using the answer bound. Let's get a good bound on v_max.

We know: T = answer ≤ sqrt(M * sum(1/P_i)). Hmm.

Alternatively bound v_max in terms of P: The answer T ≥ number of products where P_i ≤ something... Let's think: at v, cnt(v) ≈ sum_i v/(2P_i) and cost(v) ≈ sum_i v^2/(4 P_i). Let S = sum_i 1/P_i. Then cost ≈ v^2 S / 4. Requiring cost ≤ M: v ≤ 2 sqrt(M/S). And v_max ≤ that (approximately). S ≥ 1/P_max... With N=1, P=1: v ≤ 2 sqrt(1e18/1) = 2e9 ✓ (matches: T=1e9, marginals up to ~2e9). With N=2e5 all P = 2e9: S = 1e-4, v ≤ 2 sqrt(1e18/1e-4) = 2*sqrt(1e22) = 2e11. Then k_i ≈ v/(2P_i) = 2e11/4e9 = 50, k_i^2 P = 2500*2e9 = 5e12 fine. So overflow risk: k_i^2 P_i ≤ cost(v) which is bounded... but during the binary search, intermediate v values might be too large, giving huge k.

So: set hi = 2 * isqrt(M * ... ) hmm, we need a safe upper bound computed cheaply. Let's just do exponential growth: start hi = 1, double until cost(hi) > M (or hi > some cap). Each check is O(N) with the "infeasible" detection. Then binary search in [lo, hi]. The number of doublings ~ log2(v_max) ~ 62 worst case, plus binary search 62 → 124 evaluations of O(N) with numpy → fast.

But we still need overflow-safe feasibility checks. Let's write the check function:

def check(v):
    # returns (cnt, cost) if cost <= M else None (meaning cost > M)
    q = v // P   (numpy int64, v ≤ ~2e11, P int64)
    k = (q + 1) // 2
    # check overflow: find if any k_i^2 * P_i would exceed M
    ...

To avoid overflow: use the fact that if k_i > 1e9 then infeasible (as shown). Otherwise k_i ≤ 1e9, k_i^2 ≤ 1e18; then k_i^2 * P_i overflows if > 9.2e18. So we need to check whether k_i^2 > M // P_i for each i. Compute kk = k*k (≤ 1e18, fits in int64 since 9.2e18 limit ✓). Then compare kk > M // P → infeasible if any. Wait but need: k^2 * P > M ⟺ k^2 > M // P? For integers: k^2 * P > M ⟺ k^2 > M/P ⟺ k^2 ≥ floor(M/P) + 1 ⟺ k^2 > floor(M/P) = M//P ✓. So: if np.any(kk > M // P): return infeasible. Otherwise all k_i^2 ≤ M//P ≤ M ≤ 1e18, and k_i^2 * P_i ≤ M ≤ 1e18, so sum of N such ≤ 2e5 * 1e18 = 2e23 → overflow! Hmm. But wait, if each term ≤ M then the sum could still be up to N*M = 2e23 > int64 max. But we only care about feasibility: sum > M? Let's accumulate with early break... In numpy, we could clip: compute terms = kk * P (each ≤ M ≤ 1e18 ✓ no overflow), then total = terms.sum() which could overflow. Use np.float? Hmm.

Option: use Python's int for the sum: terms.tolist() then sum in Python — that's O(N) Python ops per check, 124 * 2e5 = 2.5e7 Python ops, slow-ish (~10s?). Hmm.

Better: use float128? Or do a smarter check: since we only need to know whether total ≤ M, and M ≤ 1e18, we can clip terms at M+1 and then use np.sum with clipping... still overflow in the sum.

Alternative: Use dtype=object? no.

Alternative: Use Python integers but only for products where k_i > 0. Hmm, but the check function is called ~124 times.

Hmm, maybe use numpy with float64 for the sum plus exact int64 correction? Or split: sum in chunks using np.add.reduce on int64 with... overflow is a real risk.

Alternative approach: note that total = sum_i k_i^2 P_i. If total ≤ M ≤ 1e18, then each term ≤ 1e18 and there are at most 1e18 terms... but sum overflow. Let's use a trick: compute the sum in float64 first as an estimate; if the float estimate is > 2e18 (clearly infeasible with margin), return infeasible; if < 1e17 (clearly feasible), return feasible... but we need exactness near the boundary. Hmm.

Better trick: compute terms clipped: terms = np.minimum(kk * P, BIG) where BIG = 4e18? Then sum via np.sum on int64 still overflows if there are many terms... Actually, we can do: sum in float64 to detect > 9e18; if float sum > 9e18 → definitely infeasible (since all terms ≥ 0 and the float sum with error < 1e3 or so). If float sum < 1e18 - margin, then compute exactly with int64 (no overflow because the true sum < 1e18). Hmm, but exact computation requires int64 sum which is fine if the true sum ≤ 9e18. Let's do:

fsum = terms.astype(np.float64).sum()  # approximate
if fsum > 4e18: return infeasible  # definitely > M ≤ 1e18
else: compute exact = int(terms.sum()) -- but overflow risk if actual sum near 9e18? fsum ≤ 4e18 means actual sum ≤ ~4e18 + tiny, so int64 sum won't overflow ✓ (int64 max 9.22e18). But terms themselves clipped at some cap? If a term is > 1e18 we already return infeasible via the kk > M//P check. So terms ≤ M//P * P ≤ M ≤ 1e18 each ✓. And at most 2e5 terms → sum ≤ 2e23 potential overflow, but the float check catches > 4e18. But the float sum of int64 values: converting each term to float64 loses precision but that's fine for the rough check. However, if the float sum is ≤ 4e18 but true sum is > 9.2e18? Impossible — float sum error is tiny relative. Float64 relative error ~1e-16 per op, so total error < 1e-16 * 4e18 * 2e5 = 0.08... fine. Actually the conversion error: each term converted has relative error ≤ 2^-53 ≈ 1.1e-16; summing 2e5 terms, absolute error ≤ 2e5 * 4e18 * 1.1e-16 ≈ 0.088. Negligible. But if fsum ≤ 4e18, true sum ≤ 4e18 + 0.1 → int64 sum fine ✓.

Hmm, but there's a subtlety: np.sum on int64 with values ≤ 1e18 and count 2e5: the sum could genuinely exceed int64 → overflow (wraps to negative). But we guard with the float check first. Fine.

Actually simpler: since we established that infeasible v gives cost > M, and we want cost exactly when ≤ M. Let's structure:

def cost_cnt(v):
    if v == 0: return 0, 0
    q = v // P
    k = (q + 1) >> 1
    # early infeasibility
    if k.max() > LIM: return None  # LIM = isqrt(M)+1 or 10**9
    kk = k * k   # ≤ LIM^2; need LIM^2 ≤ 9.2e18 → LIM ≤ 3.03e9. Use LIM = min(3*10**9, isqrt(M)+1)
    # check term overflow: kk * P > M?
    if np.any(kk > M // P): return None
    terms = kk * P  # ≤ M each, no overflow
    s = float(terms.sum(dtype=np.float64))  hmm

Actually let's simplify: compute fsum = np.sum(terms.astype(np.float64)). If fsum > M (with margin, say fsum > M * 1.0000001 or fsum > 2e18): return None (infeasible). Else compute total = int(np.sum(terms)) — but careful, if fsum ≤ M but true sum is up to 9e18... no: fsum ≤ M ≤ 1e18 means true sum ≤ M + 0.1, so int sum fine.

Hmm, actually if fsum ≤ M then true sum ≤ M + eps, so it fits. But then also, the true sum might be slightly > M (within eps) — negligible since M and true sum are integers: if true sum ≤ M + 0.1 and both... true sum is an integer, M is an integer; if fsum ≤ M then true sum < M + 0.1 → true sum ≤ M ✓ (since integer and < M+0.1 means ≤ M). Good.

But hmm, wait: this is getting complex. Let me reconsider — maybe pure Python is fast enough with a smaller number of iterations.

Number of binary search iterations: v range up to ~2e11 → 38 iterations if we bound properly, or with exponential search: ~40 + 40 = 80 checks. Each check in pure Python over 2e5 elements = 1.6e7 operations with big-int... too slow (maybe 15 s).

Let's use numpy — it's likely available. Let me write the numpy solution carefully.

Actually, wait. Let's reconsider the problem constraints: maybe there's a simpler approach.

Alternative approach: Sort P. Then greedy with the observation that the optimal allocation has k_i roughly λ/(2P_i). Hmm.

Alternative known solution: binary search on answer T; compute min cost as follows: binary search on λ (integer over marginal-ish values)... The standard editorial solution (AtCoder ABC ... this is ABC 293? Let me think — "There are N types of products, each having 10^100 units" — this is AtCoder ABC 262? Hmm. Actually I recall this problem: it's from ABC "Buying Chips"? Let me think of the intended solution: binary search on the answer T, and for the cost computation, binary search on x (a real value) with floor... Editorial likely: binary search over T; check: for each candidate threshold, ...

Actually here's a cleaner way to compute min cost for target T: binary search on integer c (the marginal threshold in "odd multiple" terms). For product i, if we buy k_i units, we should have (2k_i - 1) P_i ≤ ... Standard approach: binary search over the value x = the marginal price of the last unit bought; then k_i = floor((x/P_i + 1)/2) etc.

I'll just go with my approach: single binary search over marginal value v with cnt(v), cost(v), then handle the tail.

Let me re-derive the tail handling once more to be sure.

Definitions:
- Marginals: for product i and j ≥ 1: m = (2j-1) P_i.
- cnt(v) = #{marginals ≤ v} = sum_i floor((floor(v/P_i) + 1) / 2).
   Check: (2j-1)P_i ≤ v ⟺ 2j-1 ≤ v/P_i ⟺ 2j-1 ≤ floor(v/P_i) (since 2j-1 integer) ⟺ j ≤ (floor(v/P_i)+1)/2 ⟺ j ≤ floor((floor(v/P_i)+1)/2) ✓.
- cost(v) = sum of all marginals ≤ v = sum_i P_i * k_i^2 where k_i = cnt_i(v) (since 1+3+...+(2k-1) = k^2) ✓.

Min cost for T units = sum of T smallest marginals.

Answer T* = max{T : sum of T smallest ≤ M}.

Let v_max = max{v ≥ 0 : cost(v) ≤ M}. Since cost(v) ≥ v, v_max ≤ M ≤ 1e18.

Claim: T* = cnt(v_max) + floor((M - cost(v_max)) / (v_max + 1)).

Proof sketch: Let T0 = cnt(v_max), R = M - cost(v_max) ≥ 0. The T0 smallest marginals cost cost(v_max) ≤ M ✓. Any (T0+1)-th marginal has value > v_max. The smallest marginals above v_max: are there any equal to v_max+1? We showed cost(v_max+1) > M (by maximality), and cost(v_max+1) = cost(v_max) + (v_max+1)*m where m = #{marginals = v_max+1} ≥ 0. If m = 0, cost(v_max+1) = cost(v_max) ≤ M, contradiction. So m ≥ 1, and (v_max+1)*m < cost(v_max+1) - cost(v_max)... hmm, cost(v_max+1) - cost(v_max) = (v_max+1) * m exactly. And M < cost(v_max+1) so R = M - cost(v_max) < (v_max+1)*m ⟹ floor(R/(v_max+1)) ≤ m - 1... wait R < (v_max+1) m ⟹ R/(v_max+1) < m ⟹ floor(R/(v_max+1)) ≤ m-1 ✓ (for integers, floor(R/(v_max+1)) < m since R/(v_max+1) < m and floor is the greatest integer ≤ that; if m ≥ 1, floor ≤ m-1 when R/(v_max+1) < m... yes floor(R/(v_max+1)) ≤ ceil stuff; precisely floor(x) < m for x < m with m integer ⟹ floor(x) ≤ m-1 ✓).

So we can take extra = floor(R/(v_max+1)) units at value v_max+1 (there are m ≥ extra+1 ≥ extra available), all ≤ budget since extra*(v_max+1) ≤ R ✓.

Can we do better? T0 + extra + 1 units would cost cost(v_max) + extra*(v_max+1) + (next marginal > v_max+1 ... ) hmm, the (T0+extra+1)-th smallest marginal is > v_max+1 (since only m ≥ extra+1... hmm, we need: after taking extra marginals of value v_max+1 out of m available, if extra < m, then the next marginal is still v_max+1! That contradicts... wait.

Hold on. If extra ≤ m-1, then there are still marginals of value v_max+1 remaining, so we could take one more at cost v_max+1, total cost cost(v_max) + (extra+1)(v_max+1) ≤ ? We know extra = floor(R/(v_max+1)) means (extra+1)(v_max+1) > R. So taking one more would exceed budget ✓. Good, consistent.

So T* = T0 + extra ✓ (since the greedy prefix of size T0+extra has cost ≤ M, and the prefix of size T0+extra+1 has cost = cost(v_max) + (extra+1)(v_max+1) > M ✓ — this requires that the (T0+extra+1)-th smallest marginal is exactly v_max+1, which holds when extra+1 ≤ m; we have extra+1 ≤ m ✓).

Great, so the formula works. Also need v_max ≥ 0 case: cost(0) = 0 ≤ M always (M ≥ 1). So v_max ≥ 0. If v_max = 0: then T0 = cnt(0) = 0, cost(0) = 0, R = M, extra = floor(M/1) = M. Hmm, that means all products have P_i > ... wait, v_max = 0 means cost(1) > M, i.e., P_min > M. Then cnt(1) = 0 (no marginal ≤ 1 since min marginal = P_min ≥ 2 > ... wait P_min > M ≥ 1 so P_min ≥ 2). So T0 = 0, and we can't buy anything. But the formula gives extra = floor(M/(0+1)) = M, which is wrong!

Because in this case, the marginals > 0 start at P_min ≥ 2, and m = #{marginals = v_max+1 = 1} = 0, contradicting my claim that m ≥ 1. Let's recheck: cost(1) = cost(0) + 1*m = 0 + m. If m = 0, cost(1) = 0 ≤ M, so v_max ≥ 1, contradiction with v_max = 0. So v_max = 0 implies cost(1) > M, which requires m ≥ 1 (there's at least one marginal = 1). But marginals equal to 1 means P_i = 1 and j = 1 for some i. Then P_min = 1 ≤ M, so cost(1) = m ≥ 1... and M ≥ 1 so cost(1) ≤ M always in that case! So v_max = 0 can only happen if... cost(1) = m ≤ M. Since M ≥ 1 and if m ≥ 1 then cost(1) = m ≤ M would require m ≤ M. Hmm, if m ≥ 1 and m > M then cost(1) > M so v_max = 0 is possible! E.g., M = 1, P = [5]: cost(1) = 0 ≤ M = 1, so v_max ≥ 1. Hmm, in this case v_max would be larger. Let's see: P=[5], M=1: cost(v) = 0 for v < 5 (no marginals ≤ 4 since min marginal = 5). cost(5) = 5 > 1. So v_max = 4. Then T0 = cnt(4) = 0, R = 1, extra = floor(1/5) = 0 ✓. Answer 0 ✓.

Another test: M = 1, P = [1]: cost(v) = k^2 where k = floor((v+1)/2): cost(1) = 1 ≤ 1, cost(2) = 1 ≤ 1, cost(3) = 4 > 1. v_max = 2, T0 = cnt(2) = 1, R = 0, extra = 0 → answer 1 ✓.

So when could v_max = 0? Requires cost(1) > M and cost(0) = 0 ≤ M. cost(1) = m = #{marginals = 1} = #{i : P_i = 1}. If any P_i = 1 then cost(1) ≥ 1 ≥ ... M ≥ 1, so cost(1) = count of P_i=1 which could be > M? M ≥ 1, e.g., M = 1, N = 2e5, all P_i = 1: cost(1) = 2e5 > 1 = M → v_max = 0! Then T0 = 0, R = 1, extra = floor(1/1) = 1 → answer 1 ✓ (buy 1 unit for 1 yen). And m = 2e5 ≥ 1 ✓, extra ≤ m-1 ✓. Good.

Can v_max = 0 with m = 0? Then cost(1) = cost(0) = 0 ≤ M, so v_max ≥ 1. So no. Hence m ≥ 1 whenever v_max = 0 ✓. Great, the formula holds in all cases.

Wait, but one more check on the general claim: I claimed cost(v_max+1) > M by maximality of v_max, requiring v_max + 1 to be a valid search point (finite). Since cost(v) ≥ v for v ≥ 1, v_max ≤ M, so the search range [0, M] definitely contains v_max (cost(M) ≥ M... hmm, cost(M) might be > M). We need: v_max ≤ M so that the binary search over [0, M] finds it. Since cost(v) ≥ v for v ≥ 1, if v > M then cost(v) ≥ v > M, so v_max ≤ M ✓. So binary search over [0, M] where M ≤ 1e18. But that's a huge range (60 iterations) and overflow issues for huge v.

Overflow issue at huge v: k_i = floor((v//P_i + 1)/2) can be ~5e17 → k^2 overflows int64. So we need the early-infeasibility check: if k_i > isqrt(M) + 1 then infeasible... Let's define KMAX = isqrt(M) + 1 (so KMAX^2 > M). If any k_i ≥ KMAX then k_i^2 * P_i ≥ KMAX^2 > M → infeasible ✓. And k_i ≤ KMAX - 1 ≤ isqrt(M) ≤ 1e9, so k_i^2 ≤ M ≤ 1e18 fits in int64 ✓ (isqrt(1e18) = 1e9, squared = 1e18 < 9.2e18 ✓). Then terms = kk * P: kk ≤ M//P... need to check: if kk * P > M then infeasible. Compute lim = M // P (numpy division per element). If np.any(kk > lim): infeasible ✓. Else terms = kk * P ≤ M ≤ 1e18 each, and sum could overflow only if sum > 9.2e18, i.e., more than ~9 terms of size 1e18. Handle with float pre-check.

Let's just do: s = int(np.sum(terms.astype(np.float64))); if s > M: infeasible (with the tiny caveat about float rounding — use if s > M + 1 to be safe? Let's think: if the float sum > M + 0.5 then true sum > M for sure → infeasible. If float sum ≤ M + 0.5, compute exact int sum — but exact int sum might overflow if the true sum is up to 2e23. Hmm. So we need to be careful: the int sum path is only safe when the true sum ≤ 9e18.

Alternative: do the exact summation in a way that avoids overflow: use np.sum with dtype=np.int64 but check... Hmm. Alternative: since each term ≤ M and we want to know if the sum ≤ M, we can clip terms: capped = np.minimum(terms, M+1); then sum of capped could still overflow (2e5 * (M+1) = 2e23).

Hmm. Use Python's math.fsum? no.

Option: sort terms descending and accumulate with early exit in Python: too slow for large arrays? Actually if terms are all ≤ M and there are 2e5 of them, and sum ≤ M, then most terms are tiny. But worst case (feasible with big terms): e.g., 1e9 terms... no, only 2e5 terms.

Cleaner: do the summation in two int64 halves? Or: use np.sum on terms divided... Hmm.

Simplest robust approach: compute the sum using Python ints but only for the terms that are nonzero, and use numpy to find nonzero indices. Hmm, could still be 2e5 nonzero terms.

Alternative: use float64 for the sum but with a guaranteed bound: the max float error. Let's do: fs = float(np.sum(terms.astype(np.float64))). The true sum S satisfies |S - fs| ≤ N * eps * fs ≈ 2e5 * 1.1e-16 * fs = 2.2e-11 * fs. If fs ≤ 4e18, error ≤ 0.09. So if fs ≤ M - 1 (i.e., fs < M), then S < M + 0.1 → S ≤ M (integers) → feasible. If fs > M + 1, then S > M + 0.9 → S ≥ M+1 > M → infeasible. The ambiguous zone: M - 1 < fs ≤ M + 1, a range of width 2. In that zone, we can recompute exactly using int64: the true sum S ≤ fs + 0.1 ≤ M + 1.1 ≤ 1e18 + 1.1 → no overflow ✓. So in the ambiguous zone, compute exact int sum and compare with M.

Hmm, but careful: computing the exact int64 sum is safe as long as S ≤ 9.2e18. In the ambiguous zone S ≤ M+1.1 ✓. But if fs > M+1 we return infeasible without exact computation ✓. And in the case fs ≤ M - 1 we return feasible. But wait, if fs ≤ M-1 but the true sum is > M? Impossible: S ≤ fs + 0.09 < M ✓.

OK. But actually simpler: we can just always compute the exact sum when terms are small enough... Alternatively, avoid the whole issue: use a smaller v bound so that overflow doesn't happen.

Hmm, let's think about a tighter bound for v_max to make life easier.

Alternative approach that avoids big v: binary search over the answer T instead, using the "Aliens trick"? no.

Hmm, here's another thought: maybe just do the binary search over v but cap v at some value like 2*10^9 * something... but as computed earlier v_max could be ~2e11 when all P_i = 2e9 and M = 1e18. Let's check that case: P_i = 2e9 for all i, N = 2e5. S = sum 1/P_i = 2e5/2e9 = 1e-4. cost(v) ≈ v^2 S/4 = v^2 * 2.5e-5. Set = 1e18 → v^2 = 4e22 → v = 2e11 ✓. So yes v can be ~2e11. Then k_i = v/(2P_i) = 2e11/4e9 = 50, fine. So intermediate binary search values are ≤ 1e18 which give k_i up to 5e17 → k_i^2 overflow. The early check k_i ≥ KMAX = isqrt(M)+1 = 1e9+1 catches this ✓ (5e17 > 1e9+1 ✓). Good, so with that check, kk = k*k ≤ (1e9)^2 = 1e18 fits ✓.

Then the terms check kk > M//P → infeasible. If we pass, terms ≤ M. Then the sum overflow issue. Let's handle with the float approach described.

Actually, here's a cleaner way to handle the sum: since each term ≤ M ≤ 1e18 and we want to know whether sum ≤ M, we can just... hmm, note that if there are ≥ 2 terms each ≥ M+1... no, each term ≤ M.

Alternative: use np.sum(terms, dtype=np.float64) directly (numpy can sum int64 array into float64 accumulator) — same as before.

Or: split terms into "big" (≥ 2^32) and small. Sum of small ones fits in int64 if count * 2^32 ≤ 2e5 * 4.3e9 = 8.6e14 ✓ no overflow. Sum of big ones: each ≤ M ≤ 1e18, count ≤ M/2^32 = 2.3e8 — too many. Hmm, but count of big terms ≤ ... each big term ≥ 2^32 and total ≤ M... still could be 2e5 terms of 4e9 = 8e14 ✓ fits. Wait: if there are c big terms each in [2^32, M], the sum could be up to 2e5 * 1e18 → overflow. Hmm, but such a case: terms = k_i^2 P_i with k_i^2 P_i ≥ 2^32. Total sum ≤ ... we just want to know if total ≤ M. If total is huge we can return early: accumulate with numpy in chunks with overflow detection?

Honestly, the float-then-exact approach is fine. Or even simpler: use Python integers with a vectorized conversion only when needed. Let me think about the simplest correct approach:

Approach: use float64 sums to detect clearly-infeasible, and exact for the rest. Let me write:

def eval_v(v):
    # returns (cnt, cost) or None if cost > M
    if v == 0:
        return (0, 0)
    q = v // P          # int64 array
    k = (q + 1) // 2
    if k.max(initial=0) >= KMAX:   # KMAX = isqrt(M) + 1
        return None
    kk = k * k          # ≤ (KMAX-1)^2 ≤ M ≤ 1e18 ✓ (since KMAX-1 = isqrt(M), squared ≤ M)
    if np.any(kk > M // P):
        return None
    terms = kk * P      # each ≤ M ≤ 1e18, no overflow
    return terms

Then compute cnt = int(k.sum()) (k ≤ 1e9 each, count 2e5 → sum ≤ 2e14 ✓ no overflow) and cost = sum(terms) — overflow risk.

Hmm. Let's simplify: compute the cost via float first: cf = terms.sum(dtype=np.float64). If cf > 4e18 → return None (infeasible, since true sum ≥ 4e18 - eps > M ✓ as M ≤ 1e18). Else compute exact with int: but true sum ≤ 4e18 + eps < 9.2e18 ✓ safe. Then compare exact ≤ M.

Wait: if cf ≤ 4e18 then true sum S ≤ cf * (1 + 2.2e-11)... roughly S ≤ 4e18 + 0.09 ✓ fits int64 ✓.

So:
cf = terms.astype(np.float64).sum()
if cf > 4e18: return None
cost = int(terms.sum())  # safe
if cost > M: return None
return (cnt, cost)

Hmm, but "int(terms.sum())" — numpy int64 sum → Python int ✓.

Good. Also need M//P computed as numpy int64 array — fine.

Now binary search: lo = 0 (cost(0)=0 ≤ M always feasible), hi = M (cost(M) might be ≤ M! e.g., M=1e18, P large: cost(1e18)? For P=[2e9], k = (1e18//2e9 + 1)//2 = (5e8)/2 = 2.5e8, cost = (2.5e8)^2 * 2e9 = 6.25e16*2e9 = 1.25e26 > M ✓ infeasible). Hmm, but we need hi to be infeasible. Is cost(M+1) > M guaranteed? cost(v) ≥ v for v ≥ 1, so cost(M+1) ≥ M+1 > M ✓. So hi = M+1 is infeasible, lo = 0 feasible. Binary search for the largest feasible v in [0, M+1].

Number of iterations: log2(1e18) ≈ 60. Each iteration O(N) numpy ops on 2e5 elements → ~1 ms each → 60 ms ✓ fine.

Then answer = cnt(v_max) + (M - cost(v_max)) // (v_max + 1).

Let me double check with sample 1: N=3, M=9, P=[4,1,9].
Marginals: P=1: 1,3,5,7,9,...; P=4: 4,12,...; P=9: 9,27,...
Sorted: 1 (P1), 3 (P1), 4 (P4), 5(P1), 7(P1), 9(P1), 9(P9)...
cost(v):
v=1: k for P=4: floor((0+1)/2)=0; P=1: (1+1)/2=1 → k=1, cost=1; P=9: (0+1)/2=0. cnt=1, cost=1.
v=2: P=1: (2+1)//2=1 → cost 1; cnt 1.
v=3: P=1: (3+1)//2=2 → cost 4; cnt 2.
v=4: P=4: (1+1)//2=1 → cost 4 + 1 = 5; cnt 3.
v=5: P=1: (5+1)//2=3 → cost 9; plus P=4: 1 → 10 > 9. Let's compute: v=5: P=4: (5//4=1, +1)/2 = 1 → cost 1; P=1: k=3 → cost 9; P=9: (0+1)/2=0. total = 10 > 9 ✗.
v=4 is feasible with cost 5 ≤ 9, cnt=3. Check v=5..9 all infeasible? v=5: 10 > 9 ✓ infeasible. v=6: same as 5? P=1: (6+1)//2 = 3 → k=3 → cost 9 + 1 = 10 > 9. P=4: 6//4=1 → k=1. Same 10 ✗. v=7: P=1: (7+1)/2 = 4 → k=4 → cost 16 > 9 ✗. v=8: P=1: k=4 → 16 ✗. v=9: P=1: k=5 → 25 ✗. v=10: worse. So v_max = 4, T0 = 3, R = 9-5 = 4, extra = 4 // 5 = 0 → answer 3 ✓ matches sample.

Sample 2: N=10, M=1000, P = [2,15,6,5,12,1,7,9,17,2]. Expected 53.

Let's trust the formula. Let me quickly sanity check by computing min cost for T=53 with cheapest products. Sorted P: 1,2,2,5,6,7,9,12,15,17.

Greedy marginal: take smallest marginals. Let's estimate: marginal (2j-1)P. Let's compute for a threshold v, k_i = floor((floor(v/P)+1)/2), cost = sum k_i^2 P_i, cnt = sum k_i.

Try v = 25:
P=1: floor(25/1)=25 → k=(26)//2=13 → cost 169, cnt 13
P=2: 25//2=12 → k=13//2=6 → cost 36*2=72, cnt 6
P=2: same → 72, 6
P=5: 5 → k=3 → 9*5=45, cnt 3
P=6: 4 → k=2 → 4*6=24, cnt 2
P=7: 3 → k=2 → 4*7=28, cnt 2
P=9: 2 → k=1 → 9, cnt 1
P=12: 2 → k=1 → 12, cnt 1
P=15: 1 → k=1 → 15, cnt 1
P=17: 1 → k=1 → 17, cnt 1
Total cnt = 13+6+6+3+2+2+1+1+1+1 = 36. cost = 169+72+72+45+24+28+9+12+15+17 = 463. ≤ 1000 ✓.

v=40:
P=1: 40//1=40 → k=41//2=20 → 400, cnt 20
P=2: 20 → k=21//2=10 → 100*2=200 each → two products: 400, cnt 20
P=5: 8 → k=9//2=4 → 16*5=80, cnt 4
P=6: 6 → k=7//2=3 → 9*6=54, cnt 3
P=7: 5 → k=3 → 9*7=63, cnt 3
P=9: 4 → k=2 → 4*9=36, cnt 2
P=12: 3 → k=2 → 4*12=48, cnt 2
P=15: 2 → k=1 → 15, cnt 1
P=17: 2 → k=1 → 17, cnt 1
cnt = 20+20+4+3+3+2+2+1+1 = 56. cost = 400+200+200+80+54+63+36+48+15+17 = 1113 > 1000 ✗.

So v_max is somewhere between 25 and 40. Let's find exact: we need cost ≤ 1000.

v=35:
P=1: 35 → k=36//2=18 → 324, cnt 18
P=2: 17 → k=18//2=9 → 81*2=162 each → 324, cnt 18
P=5: 7 → k=4 → 16*5=80, cnt 4
P=6: 5 → k=3 → 54, cnt 3
P=7: 5 → k=3 → 63, cnt 3
P=9: 3 → k=2 → 36, cnt 2
P=12: 2 → k=1 → 12, cnt 1
P=15: 2 → k=1 → 15, cnt 1
P=17: 2 → k=1 → 17, cnt 1
cnt = 18+18+4+3+3+2+1+1+1 = 51, cost = 324+162+162+80+54+63+36+12+15+17 = 925 ≤ 1000 ✓.

v=36: P=1: 36 → k=37//2=18 → 324 (same). P=2: 18 → k=19//2=9 → same 162 each. So cnt/cost same as 35: cnt 51, cost 925 ✓ feasible.
v=37: P=1: 37 → k=38//2=19 → 361, cnt 19; P=2: 18 → 9 → 162 each; others same as v=35? P=5: 7 → 4 → 80; P=6: 6 → 3 → 54; P=7: 5 → 3 → 63; P=9: 4 → 2 → 36; P=12: 3 → 2 → 48 (cnt 2); P=15: 2 → 1 → 15; P=17: 2 → 1 → 17.
cnt = 19+9+9+4+3+3+2+2+1+1 = 53. cost = 361+162+162+80+54+63+36+48+15+17 = 998 ≤ 1000 ✓ feasible!
v=38: P=1: 38 → k=39//2=19 → 361; P=2: 19 → k=10 → 100*2=200 each = 400, cnt 20; others same as v=37: P=5: 38//5=7 → 4 → 80; P=6: 6 → 3 → 54; P=7: 5 → 3 → 63; P=9: 4 → 2 → 36; P=12: 3 → 2 → 48; P=15: 2 → 1 → 15; P=17: 2 → 1 → 17.
cnt = 19+10+10+4+3+3+2+2+1+1 = 55, cost = 361+200+200+80+54+63+36+48+15+17 = 1074 > 1000 ✗.
v=39, 40: worse (cost ≥ v... cost(40) = 1113 > 1000; and cost is non-decreasing) ✗.

So v_max = 37, T0 = 53, cost = 998, R = 2, extra = 2 // 38 = 0 → answer 53 ✓ matches sample 2!

Now, is v_max = 38..1000 all infeasible? cost is monotone non-decreasing, and cost(38) = 1074 > 1000, so yes all v ≥ 38 infeasible ✓.

The approach works. Now let's also double check the claim cost(v) ≥ v for v ≥ 1 — needed to bound v_max ≤ M for the binary search upper bound. Proof: at least one marginal ≤ v (v ≥ 1 and min marginal ≥ 1... hmm, min marginal = P_min which might be > v!). If no marginals ≤ v, cost(v) = 0 < v. Oops. So cost(v) ≥ v only when cnt(v) ≥ 1.

So the upper bound hi = M+1 might not be infeasible! E.g., P = [2e9], M = 1e18: cost(v) = 0 for v < 2e9. But cost(M+1) = huge, fine. But consider M = 10 and P = [100]: cost(11) = 0 ≤ 10 → hi = M+1 = 11 is feasible. Then the binary search "largest feasible in [0, hi]" would return hi = 11, but v_max might be bigger (199, say). Does that matter? The binary search would converge to the largest feasible v in [0, hi]; if hi is feasible we get hi, but then cost(hi) ≤ M and R = M - cost(hi), extra = R // (hi+1)... but v_max is actually larger. Hmm, the formula requires v_max to be the true maximum.

So let's set hi = M+1 but handle: if cost(hi) ≤ M, then... Actually let's set the search upper bound to something definitely infeasible. What's a safe upper bound? If v ≥ 2e9... hmm. Let's think: if v ≥ P_i for some i, then product i has at least 1 marginal ≤ v contributing cost ≥ ... Let's take the minimum P = p_min. For v ≥ p_min: cnt(v) ≥ 1. Then cost(v) ≥ ... earlier proof: for a single product with k marginals ≤ v: cost = k^2 P and (2k-1) P ≤ v so cost ≥ k^2 P ≥ (k(2k-1)/2)*P*(2/(2k-1))... let's redo: k^2 P vs v: v ≥ (2k-1)P. k^2 P / ((2k-1) P) = k^2/(2k-1) ≥ 1 for k ≥ 1 ✓ (k^2 ≥ 2k-1 ⟺ (k-1)^2 ≥ 0 ✓). So cost ≥ v when cnt(v) ≥ 1 ✓.

So for v ≥ p_min, cost(v) ≥ v. Take v0 = max(M+1, p_min+1): for v = max(M+1, p_min) hmm. Let hi = M + p_min + 1? Simpler: hi = M + p_min + 1 where p_min = min(P). Then hi ≥ p_min (so cnt ≥ 1) and hi > M so cost(hi) ≥ hi > M ✓ infeasible. Also v_max ≤ M ✓ (since for v > M, either cost(v)=0 < ... hmm, wait: for v > M with cnt(v) = 0, cost(v) = 0 ≤ M → feasible! But cnt(v)=0 for v < p_min ≤ ... so if v > M and v < p_min... then p_min > M ≥ ... so p_min > M. But then hi = M + p_min + 1 > p_min > M and v_max ≥ p_min - 1 > M. So v_max might exceed M!

Right: v_max can exceed M? cost(v_max) ≤ M and cnt(v_max) ≥ 1 requires v_max ≤ cost(v_max) ≤ M. If cnt(v_max) = 0 then cost = 0 and v_max could be as large as p_min - 1 (with everything feasible). Example: N=1, P=[100], M=10: cost(v)=0 for v ≤ 99, cost(100) = 100 > 10. v_max = 99, T0 = 0, R = 10, extra = 10 // 100 = 0 → answer 0 ✓. Good, the formula still works if v_max is correct. But if we binary search in [0, hi] and hi = M+1 = 11 (feasible), we'd get v_max' = 11, T0 = 0, R = 10, extra = 10//12 = 0 → answer 0 ✓. Still correct in this case, but in general?

Hmm, let's be careful. If we get v' > v_max where cost(v') ≤ M: then T0' = cnt(v') ≥ cnt(v_max) = T0 and R' = M - cost(v') ≤ R. Formula gives T0' + R'//(v'+1). Is this correct? Hmm. Since cnt(v')=cnt(v_max) here (both 0 in the example)... In general the issue: for v between v_max and p_min, cost = 0 and cnt = 0. So T0' = 0, R' = M, extra = M // (v'+1). If v' + 1 ≤ P_min, then extra = M//(v'+1) ≥ ... this overcounts! E.g., N=1, P=[100], M=50, hi = 51: cost(51) = 0 ≤ 50 → v' = 51, T0=0, R=50, extra = 50//52 = 0 → answer 0 ✓ (correct since 50 < 100 can't buy anything). Hmm, extra = M//(v'+1) where v'+1 = 52 < P=100: floor(50/52) = 0 ✓ correct.

But another case: N=1, P=[100], M=150. hi = M+1 = 151. cost(151): P=100, k = (1+1)//2 = 1 → cost 100 ≤ 150 ✓ feasible. v=199: k = (1+1)//2 = 1 → cost 100 ✓ feasible. v=200: k=(2+1)//2=1 → cost 100 ✓. v=299: (2+1)//2 = 1 → 100. v=300: k=(3+1)/2=2 → cost 400 > 150. So v_max = 299, T0 = 1, R = 50, extra = 50//300 = 0 → answer 1 ✓. With hi = 151 (if hi were M+1 = 151, feasible), we'd get v' = 151, T0 = 1, R = 50, extra = 50//152 = 0 → answer 1 ✓. Same.

In general, if we return some v' with cost(v') ≤ M but v' isn't maximal, the formula cnt(v') + (M - cost(v'))//(v'+1) might overcount when v'+1 ≤ P_i for some i... Let's see: the danger is if there are no marginals at value v'+1 but the formula adds floor(R/(v'+1)) units. When is there no marginal equal to v'+1? E.g., P = [10], M = 1000: marginals 10, 30, 50, 70, 90, ...; cost(v) for v = 89: k=4 (10,30,50,70) → cost = 16*10 = 160. For v=90: k=5 → 25*10=250. v_max: need cost ≤ 1000: k^2*10 ≤ 1000 → k ≤ 10 → k=10 → v ≥ 19*10 = 190. cost = 100*10 = 1000 ≤ 1000 ✓. v=209: k = (20+1)//2 = 10 → cost 1000 ✓. v=210: k = (21+1)//2 = 11 → 121*10 = 1210 > 1000 ✗. So v_max = 209, T0 = 10, R = 0, extra = 0 → answer 10 ✓ (buy 10 units for 1000 yen ✓).

Now suppose hi = M+1 = 1001 were feasible... it's not. Fine.

To be safe, let's set hi = max(M, p_min) + max(...)? Let's just make hi definitely infeasible: hi = M + p_min + 1 works: cost(hi) ≥ hi > M if cnt(hi) ≥ 1. cnt(hi) ≥ 1 requires hi ≥ p_min: hi = M + p_min + 1 ≥ p_min ✓ (M ≥ 1). So cost(hi) ≥ hi = M + p_min + 1 > M ✓ infeasible.

But hi could be ~1e18 + 2e9, fine. Binary search over [0, hi] with ~61 iterations ✓.

Actually, hmm, but is v_max ≤ M? For v > M: if cnt(v) ≥ 1 then cost(v) ≥ v > M → infeasible ✓; if cnt(v) = 0 then cost(v) = 0 ≤ M → feasible. So the largest feasible v might be ≥ p_min - 1 only in the case where all of [0, p_min-1] is feasible with cost 0... Actually if v > M is feasible, then cnt(v) = 0, meaning v < p_min ≤ all P_i, so M < v < p_min. In that case, cost(v) = 0, cnt(v) = 0, R = M, extra = M // (v+1). Since v+1 ≤ p_min and the smallest marginal is p_min ≥ v+1... floor(M/(v+1)) could be > 0! E.g., M = 10, P = [100]: v = 11 (> M=10), feasible (cnt=0, cost=0). If binary search returned 11: extra = 10//12 = 0 ✓. Hmm, what if M = 100, P = [1000]? hi = M+1 = 101: cost(101) = 0, feasible → v' = 101, T0 = 0, R = 100, extra = 100//102 = 0 ✓ answer 0 ✓ (correct: 100 < 1000).

But with hi = M + p_min + 1 = 100+1000+1 = 1101, the binary search would find v_max = 999 (cost(1000) = 1000 ≤ 100 ✓? cost(1000) = 1000 > 100 ✗). Let's redo: M=100, P=[1000]: marginals 1000, 3000,...; cost(v) = 0 for v ≤ 999; cost(1000) = 1000 > 100. So v_max = 999, T0 = 0, R = 100, extra = 100//1000 = 0 → answer 0 ✓.

With hi = M+p_min+1 = 1101, binary search finds v_max = 999 correctly ✓.

Great, using hi = M + p_min + 1 ensures we find the true v_max (as long as the largest feasible v is ≤ hi, which it is: v_max ≤ ... hmm, could v_max > hi? For v > hi ≥ p_min, cnt ≥ 1 → cost ≥ v > hi > M → infeasible ✓. So v_max ≤ hi ✓).

Good. Also, note that with hi ≥ p_min, we're guaranteed cnt(hi) ≥ 1 → cost(hi) ≥ hi > M ✓ so the binary search has a proper infeasible upper bound.

Now about the overflow: v up to ~1e18 + 2e9. q = v // P_i, k = (q+1)//2 could be ~5e17 → k*k overflow. But we check `if k.max() >= KMAX: return None` BEFORE squaring ✓. KMAX = isqrt(M) + 1 ≈ 1e9+1. k ≤ 5e17 ≥ KMAX → caught ✓. But computing k itself doesn't overflow (k ≤ 5e17 ✓). Then kk = k*k where k < KMAX = isqrt(M)+1 → kk ≤ (isqrt(M)+1)^2 ≤ M + 2*isqrt(M) + 1 ≈ 1e18 ✓ fits.

Then check np.any(kk > M//P) → terms = kk*P ≤ M ✓ no overflow per term.

Then sum: use float check as described.

Alternatively, we could reduce risk: note that if cost ≤ M ≤ 1e18, then... let me just implement the float-guarded exact sum.

Actually, here's an even simpler approach for the sum: compute terms, then if terms.size is large... hmm. Let's do:

fs = terms.sum(dtype=np.float64)
if fs > 1e18:  # clearly > M since M ≤ 1e18
    return None
s = int(terms.sum())
return (int(k.sum()), s)

Hmm, but if fs ≤ 1e18, the true sum ≤ 1e18 + tiny ✓ no int64 overflow ✓. And then compare s ≤ M. But careful: fs > 1e18 threshold vs M ≤ 1e18: if M = 1e18 exactly and true sum = 1e18, then fs ≈ 1e18 might come out slightly above 1e18 → we'd return None incorrectly! Use a threshold with margin: if fs > 4e18: return None (since true sum ≥ fs - tiny > 4e18 > M ✓). Else true sum ≤ 4e18 + tiny < 9.2e18 ✓ exact sum safe.

Wait, but if the true sum is, e.g., 1e19, then fs ≈ 1e19 > 4e18 → return None ✓ correct.

Alright. Let me also handle the k.sum() overflow: k_i < KMAX ≈ 1e9, N = 2e5 → sum ≤ 2e14 ✓ fine.

Now let's write the code:

```python
import sys
import numpy as np
from math import isqrt

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); M = int(data[1])
    P = np.array(data[2:2+n], dtype=np.int64)
    pmin = int(P.min())
    KMAX = isqrt(M) + 1
    lim = M // P  # array
    
    def eval_v(v):
        # returns (cnt, cost) if cost <= M else None
        if v == 0:
            return (0, 0)
        k = (v // P + 1) // 2
        if k.max() >= KMAX:
            return None
        kk = k * k
        if np.any(kk > lim):
            return None
        terms = kk * P
        if terms.sum(dtype=np.float64) > 4e18:
            return None
        cost = int(terms.sum())
        if cost > M:
            return None
        return (int(k.sum()), cost)
    
    lo, hi = 0, M + pmin + 1
    # lo feasible, hi infeasible; find largest feasible v
    while lo < hi:
        mid = (lo + hi + 1) // 2
        r = eval_v(mid)
        if r is None:
            hi = mid - 1
        else:
            lo = mid
    cnt, cost = eval_v(lo)
    ans = cnt + (M - cost) // (lo + 1)
    print(ans)

main()
```

Wait — `k.max()` when v // P: for v large and P=1, k ≈ 5e17 ✓ fine.

Edge: `v // P` with numpy int64 and v a Python int up to ~1e18 — numpy will handle if v fits in int64 ✓ (1e18 + 2e9 < 9.2e18 ✓). But careful: numpy 2.0 might complain about Python int conversion? `v // P` where v is a Python int and P is np.int64 array: numpy will convert v to int64 (fits) ✓. In NumPy 2, converting a Python int that fits is fine.

`np.any(kk > lim)`: lim = M // P as numpy array ✓.

Performance: binary search ~61 iterations, each doing a few numpy ops on 2e5 elements: division (int64 division is somewhat slow, ~1-2 ms for 2e5), plus a few others → maybe 5 ms each → 300 ms ✓ fine.

Hmm, one concern: the binary search range [0, M+pmin+1] is up to ~1e18 → log2 ≈ 60 iterations ✓.

Let me double check the formula derivation for correctness once more, especially the case where cost(v_max) ≤ M but there could be a better solution with fewer... no, we're maximizing units.

Also potential issue: the answer might exceed... it's fine.

Let me re-verify the key claim: T* = cnt(v_max) + floor(R/(v_max+1)) where R = M - cost(v_max).

We know min-cost function: mincost(T) = sum of T smallest marginals (m1 ≤ m2 ≤ ...). T* = max{T: mincost(T) ≤ M}.

Let T0 = cnt(v_max) (number of marginals ≤ v_max), cost(v_max) = sum of those = mincost(T0) ≤ M ✓.

The next T - T0 marginals for T > T0 all have value ≥ v_max + 1... and specifically, the (T0+1)-th smallest marginal: is it exactly v_max+1? We showed there's at least one marginal equal to v_max+1 (call it m ≥ 1). Then the (T0+1)-th smallest = v_max+1 ✓.

mincost(T0 + e) = cost(v_max) + e*(v_max+1) for 0 ≤ e ≤ m (as long as e ≤ m, since the first m marginals after those ≤ v_max are all equal to v_max+1) ✓.

max e with cost(v_max) + e(v_max+1) ≤ M: e = floor(R/(v_max+1)) ✓ (valid as long as this e ≤ m, which we proved).

For T > T0 + e: mincost(T) > M? If T ≤ T0 + m: mincost(T) = cost(v_max) + (T-T0)(v_max+1) > cost(v_max) + (e+1)(v_max+1) > M ✓. If T > T0+m: mincost(T) ≥ mincost(T0+m) > M ✓. So T* = T0 + e ✓.

Now let's double-check cnt and cost formulas once more with an example. P=1, v=1: q = 1, k = (1+1)//2 = 1 ✓ (marginal 1 ≤ 1 ✓). v=2: q=2, k=(2+1)//2 = 1 ✓ (marginals for P=1: 1,3,5,...; ≤2 → just 1 ✓). v=3: k=(3+1)//2 = 2 ✓ (1,3 ✓). v=4: (4+1)//2 = 2 ✓. v=5: (5+1)//2=3 ✓ (1,3,5). ✓

P=2, v=3: q=1, k=1 ✓ (marginal 2 ≤ 3 ✓). v=5: q=2, k=1 ✓ (2 only, next is 6). v=7: q=3, k=2 ✓ (2,6 ✓). v=6: q=3, k=2 ✓. ✓

Good.

Now, potential edge case: what if N products with huge P and small M so answer = 0. E.g., N=1, M=1, P=[2]: pmin=2, hi = 1+2+1 = 4. eval_v(4): k = (4//2+1)//2 = (2+1)//2 = 1, kk=1, lim = 1//2 = 0 → kk=1 > 0 → None ✓ infeasible. So all v ≥ 1 infeasible → v_max = 0, cnt=0, cost=0, ans = 0 + (1-0)//1 = 1?? That's WRONG! The answer should be 0 (can't buy anything with 1 yen when P=2).

Uh oh. Let's check: v_max = 0 → lo = 0, and formula gives ans = 0 + M//(0+1) = M = 1. But the correct answer is 0.

Where did my proof break? I claimed m = #{marginals = v_max+1} ≥ 1. Here v_max+1 = 1 and marginals equal to 1: none (P=2). So m = 0 and cost(1) = cost(0) = 0 ≤ M = 1, so v_max ≥ 1 by maximality — contradiction with v_max = 0! Indeed: cost(1) = 0 ≤ 1, so 1 is feasible, so v_max ≥ 1. Then continue: cost(v) = 0 for v ≤ 1 (marginal 2 > v). cost(2) = 4 > 1 ✗. So v_max = 1, T0 = cnt(1) = 0, R = 1, extra = 1 // 2 = 0 → answer 0 ✓.

So my binary search over [0, hi] with hi = M + pmin + 1 would find v_max = 1 correctly ✓. In this example, the search: is hi=4 infeasible? Yes ✓. mid=2: eval_v(2): k=(1+1)//2=1, kk=1 > lim=0 → None ✓ infeasible → hi=1. mid=1: k=(0+1)//2 = 0 → kk=0, lim=0, 0>0 false → terms=0, cost=0 ≤ 1 → feasible → lo=1. So lo=1 ✓. ans = 0 + 1//2 = 0 ✓.

So the earlier concern was a mis-analysis on my part; the binary search correctly finds v_max as the largest feasible v, which handles the "flat" regions. Good. The only issue is when the largest feasible v in the search range is less than the true v_max — impossible since hi is infeasible and the search finds the largest feasible in [0, hi], and v_max ≤ hi ✓.

So the formula requires: v_max = largest v with cost(v) ≤ M (globally). We proved v_max ≤ hi ✓ and hi is infeasible ✓, so binary search finds the global v_max ✓.

And the proof of m ≥ 1 (there's a marginal equal to v_max + 1) holds because cost(v_max+1) > M (by maximality, since v_max+1 ≤ hi... wait, we need v_max + 1 to be within the search range for the maximality argument. If v_max = hi, then v_max+1 = hi which is infeasible ✓ (it's in the search space conceptually — we know cost(hi) > M). So fine ✓.

Good.

Another test: N=1, M=1, P=[1]: hi = 1+1+1 = 3. eval_v(3): k=(3+1)//2=2, kk=4, lim = 1//1 = 1 → 4 > 1 → None ✓. v=2: k=(2+1)//2=1, kk=1 > lim=1? No → terms = 1*1 = 1, cost = 1 ≤ 1 ✓ feasible, cnt=1. v=3 infeasible. So v_max=2, cnt=1, cost=1, R=0, extra=0 → answer 1 ✓ (buy 1 unit for 1 yen ✓).

Another: M=4, P=[1]: marginals 1,3,5. mincost(1)=1, mincost(2)=4 ≤ 4, mincost(3)=9 > 4 → answer 2. Search: v=3: k=2, cost=4 ≤ 4 ✓ feasible; v=4: k=(4+1)//2=2 → cost 4 ✓ feasible; v=5: k=3 → cost 9 ✗; so v_max=4, cnt=2, cost=4, R=0 → answer 2 ✓.

Another test with extra: M=5, P=[4]: marginals 4, 12. mincost(1)=4 ≤ 5, mincost(2)=16 ✗ → answer 1. Search: v=4: k=(1+1)//2=1, kk=1, lim=5//4=1 → 1>1? No → cost=4 ≤ 5 ✓ cnt=1. v=5: same k=1 → cost 4 ✓. v=6: k=(1+1)//2=1 → 4 ✓. v=7: (1+1)//2=1 → 4 ✓ (7//4=1). v=8: (2+1)//2=1 → 4 ✓. v=9: 9//4=2 → k=1 → 4 ✓. v=10: (2+1)//2=1 → 4 ✓. v=11: 11//4=2 → k=1 → 4 ✓. v=12: 12//4=3 → k=2 → cost 4*4=16 ✗. So v_max=11, cnt=1, cost=4, R=1, extra = 1//12 = 0 → answer 1 ✓.

Another with extra > 0: M=6, P=[1]: marginals 1,3,5,7. mincost: 1,4,9. mincost(2)=4 ≤ 6, mincost(3)=9 ✗ → answer 2. Search: v=4: k=(4+1)//2=2 → cost 4 ✓; v=5: k=3 → 9 ✗; v=6: k=(6+1)//2=3 → 9 ✗; v=7: k=4 → 16 ✗... so v_max=4, cnt=2, cost=4, R=2, extra = 2//5 = 0 → 2 ✓.

Another where extra > 0: need cost(v_max) + (v_max+1) > M but R ≥ v_max+1 — impossible by definition. Hmm, R ≥ v_max + 1 means M - cost(v_max) ≥ v_max+1, i.e., cost(v_max) + (v_max+1) ≤ M. And if there's a marginal = v_max+1 then mincost(cnt+1) ≤ M → T* > cnt. So extra = floor(R/(v_max+1)) ≥ 1 requires a marginal = v_max+1 to exist (which it does, proven). Example: M=10, P=[1,1]: marginals: 1,3,5,7,... for each. Sorted: 1,1,3,3,5,5,7,7,... cost(1) = 1+1 = 2, cnt=2; cost(2)=2, cnt=2; cost(3) = 1+3+1+3 = 8, cnt=4; cost(4)=8, cnt 4; cost(5) = 1+3+5 + 1+3+5 = 18 ✗. So v_max=4, cnt=4, cost=8 ≤ 10, R=2, extra = 2//5 = 0 → answer 4. Check: buy 2 of each: cost 2*(4+9)=26 ✗. Buy 1 each: 2 yen. Buy 2 of one, 1 of other: 4+1+1 = 6 ≤ 10, 3 units. Buy 2 and 2: 2*(1+4) = 10 ≤ 10 → 4 units ✓. Buy 3 of one: 9 + 1 = 10 → 4 units. Can we do 5? cheapest 5 marginals: 1,1,3,3,5 = 13 > 10 ✗. So 4 ✓.

Example with extra > 0: need cost(v_max) < M and there's a marginal at v_max+1 with budget ≥ v_max+1 remaining... but we showed R < (v_max+1)*m, and extra = floor(R/(v_max+1)) ≥ 1 requires R ≥ v_max+1 → (v_max+1)*m > v_max+1 → m ≥ 2. So need at least 2 products with the same marginal value v_max+1 and enough budget. E.g., M = 10, P = [1, 1, 1]: marginals per product: 1,3,5,7,...; cost(2): each has k=1 → cost 3, cnt 3. cost(4): each k=2 → cost 3*4 = 12 > 10 ✗. So v_max=2 or 3: cost(3) = 3+3+3 = 9 ≤ 10 ✓, cnt=3, cost=9, R=1, extra = 1//4 = 0 → answer 3. Check: buy 1 each = 3 yen, 3 units; 4 units: cheapest 4 marginals: 1,1,1,3 = 6 ≤ 10 ✓! Wait, that contradicts.

Hmm! Let me recompute. cost(v) = sum of all marginals ≤ v. For v=2: marginals ≤ 2 are 1,1,1 (one per product) → cost 3, cnt 3 ✓. v=3: marginals ≤ 3: 1,1,1,3,3,3 → cost = 3*1 + 3*3 = 12, cnt = 6. Oh I made an error: cnt(v) counts all marginals ≤ v, and cost includes all of them. Let me redo with the formula: P=1, v=3: k = (3//1+1)//2 = 2 → cost = k^2*P = 4 per product → 12 total, cnt = 6 ✓. So cost(3) = 12 > 10 ✗. cost(2) = 3 ✓ (k=1 each). cost(1)=3 ✓, cost(0)=0. So v_max = 2 (cost(3)=12 > 10). Then cnt=3, cost=3, R=7, extra = 7//3 = 2 → answer 3+2 = 5. Check: is 5 achievable? Cheapest 5 marginals: 1,1,1,3,3 = 9 ≤ 10 ✓. 6 units: 1,1,1,3,3,3 = 12 > 10 ✗. So answer 5 ✓.

Now the marginal = v_max+1 = 3: m = 3 (three products have marginal 3). extra = 2 ≤ m-1 = 2 ✓.

Now let's also verify the formula in a case where m is large and R is large-ish. Fine.

Let me now also double check the "cost(v) ≥ v" claim used for bounding hi — actually I used it only to argue cost(hi) > M via cnt(hi) ≥ 1 and cost ≥ v. Let me re-verify: hi = M + pmin + 1 ≥ pmin, so cnt(hi) ≥ 1 (product with pmin has marginal pmin ≤ hi ✓). cost(hi) ≥ hi (proved: for each product, its contribution k_i^2 P_i ≥ (largest marginal ≤ v for that product) if k_i ≥ 1; and the largest marginal ≤ v is ≤ v; hmm, careful: cost(v) = sum_i k_i^2 P_i ≥ sum_i [k_i ≥ 1] * (2k_i-1)P_i ≥ max_i (2k_i - 1)P_i = the largest marginal ≤ v ≥ pmin... but is that ≥ v? Not necessarily!

Hmm. Let me redo: is cost(v) ≥ v when cnt(v) ≥ 1? Take product i with k_i ≥ 1: k_i^2 P_i ≥ ? We know (2k_i - 1)P_i ≤ v and (2k_i+1)P_i > v. So v < (2k_i+1)P_i ≤ (2k_i+1)P_i. And k_i^2 P_i vs (2k_i+1)P_i: k_i^2 ≥ 2k_i+1 for k_i ≥ 3. For k_i = 1: 1 vs 3 → cost < v possible. For k_i = 2: 4 vs 5 → cost < v possible.

Example: P = [10], v = 19: cnt = 1 (marginal 10), cost = 10 < 19. So cost(v) ≥ v fails!

OK so my bound is wrong. Let's re-derive the upper bound for hi more carefully.

We want hi such that cost(hi) > M guaranteed. Let's think: cost(v) is non-decreasing and → ∞. We need an explicit bound.

Let p = pmin. For v ≥ p: cnt(v) ≥ 1. cost(v) ≥ p * cnt(v)^2 / ... hmm. Let's lower bound cost(v) in terms of v: For each product i, k_i^2 P_i where k_i ≈ v/(2P_i). If v ≥ 3P_i for the product achieving... Let's consider the product with the smallest P (call p). Its k = (floor(v/p)+1)//2 ≈ v/(2p). If v ≥ 3p, then k ≥ ... let q = floor(v/p) ≥ 3, k = (q+1)//2 ≥ 2, and k ≥ (q+1)/2 - 1/2 = q/2 ≥ (v/p - 1)/2. Then k^2 p ≥ p * q^2/4 ≥ p (v/p)^2/4 = v^2/(4p). So cost(v) ≥ v^2/(4p) for v ≥ 3p.

So cost(v) > M when v^2/(4p) > M → v > 2 sqrt(M p). So hi = max(3p, 2*isqrt(M*p) + 2) + 1 would be infeasible. Hmm, but also need hi ≥ ... Let's just set hi = max(3*p + 10, 2*isqrt(M*p) + 10). With M ≤ 1e18, p ≤ 2e9: isqrt(M*p) ≤ isqrt(2e36) = 1.41e18 → hi ≤ ~3e18 ✓ still fits int64 (9.2e18) ✓. But v // P with v ~ 3e18 fine ✓.

Hmm, but with such large hi, intermediate k values: k = (hi//P + 1)//2 could be up to (3e18/1+1)/2 = 1.5e18 → caught by the KMAX check before squaring ✓.

Alternatively, simply: exponential search upward from 1 to find an infeasible point (doubling), which is robust. Each check is O(N). ~62 doublings worst case. Then binary search in [hi/2, hi] ~62 iterations. Total ~124 checks, each ~1-3 ms → ~0.3 s ✓ fine.

Actually, simpler: just use the analytic bound but verify feasibility: compute hi = max(3*p + 10, 2*isqrt(M*p) + 10); if eval_v(hi) is feasible (shouldn't be), double until infeasible. Let's include a safety loop:

hi = max(3*p + 10, 2*isqrt(M*p) + 10)
while eval_v(hi) is not None:
    hi *= 2
    # guard against infinite loop; but it will terminate

Hmm, careful with hi overflow if the loop runs long — it won't since cost grows.

Actually, let me reconsider: with the analytic bound hi = max(3p+10, 2*sqrt(M p)+10): is it guaranteed infeasible? cost(hi) ≥ hi^2/(4p) when hi ≥ 3p. If hi = 3p+10 and also hi ≤ 2 sqrt(Mp) + 10... then we take the max so hi ≥ 2 sqrt(Mp)+10 → hi^2/(4p) ≥ (2 sqrt(Mp))^2/(4p) = M ✓ so cost(hi) > M... hmm, ≥ M, need > M. hi ≥ 2 sqrt(Mp) + 10 → hi^2/(4p) ≥ (2sqrt(Mp)+10)^2/(4p) = M + 10 sqrt(Mp)/p + 25/p > M ✓. But this is a real-valued bound; the integer k^2 p ≥ v^2/(4p) derivation: k ≥ q/2 where q = floor(v/p) ≥ v/p - 1. So k^2 p ≥ p(v/p - 1)^2/4 = (v - p)^2/(4p). Need (v-p)^2/(4p) > M → v > p + 2 sqrt(M p). So set hi = max(3p, p + 2*isqrt(M*p) + 5) + 5. Let's be generous: hi = max(3*p, p + 2*isqrt(M*p) + 10) + 10.

Let me double check the derivation with p and v ≥ 3p: q = floor(v/p) ≥ 3 ✓. k = (q+1)//2 ≥ q/2 (since (q+1)/2 ≥ q/2 ✓, and floor((q+1)/2) ≥ (q+1)/2 - 1/2 = q/2 ✓). q ≥ v/p - 1 ✓. So k ≥ (v/p - 1)/2 = (v-p)/(2p) ✓. k^2 p ≥ p (v-p)^2/(4p^2) = (v-p)^2/(4p) ✓.

So with v = hi = max(3p, p + 2*isqrt(Mp)+10) + 10: hi ≥ p + 2 sqrt(Mp) + 10 → (hi - p)^2/(4p) ≥ (2sqrt(Mp)+10)^2/(4p) > M ✓ → cost(hi) > M ✓ infeasible ✓.

And hi ≥ 3p + 10 ≥ 3p ✓ so the derivation applies ✓.

Max value of hi: p ≤ 2e9, M ≤ 1e18 → isqrt(M*p) ≤ isqrt(2e36) ≈ 1.414e18 → hi ≈ 2.83e18 + ... < 9.2e18 ✓ fits int64 ✓. But careful: `M*p` as a Python int ✓ fine, isqrt ✓ exact.

Then the binary search over [0, hi] with hi up to 2.83e18 → log2 ≈ 62 iterations ✓.

But wait — the intermediate k values in eval_v for large v: k = (v//P + 1)//2 up to 1.4e18, then `k.max() >= KMAX` → return None ✓ (no squaring). ✓

But careful: `v // P` where v is a Python int of 2.8e18 and P is np.int64 array: numpy will try to convert v to int64 → fits ✓. In NumPy ≥ 1.24/2.0, Python int + int64 array works if it fits. ✓

Hmm, but there's a subtlety: NumPy 2.0 raises OverflowError if the Python int doesn't fit in int64. 2.83e18 < 9.22e18 ✓.

Let me also double check `lim = M // P` — M is a Python int up to 1e18, P int64 array ✓ → numpy int64 array ✓.

And `kk > lim` comparison ✓.

One more consideration: `terms = kk * P` where kk ≤ isqrt(M)^2 ≤ M ≤ 1e18 and P ≤ 2e9 — but we only compute terms after verifying kk ≤ lim = M//P, so terms = kk*P ≤ (M//P)*P ≤ M ✓ no overflow ✓.

And `terms.sum(dtype=np.float64)` — fine. Then `int(terms.sum())` — safe as argued (float sum ≤ 4e18 → true sum ≤ ~4e18).

Hmm, wait: the check order. I do `if terms.sum(dtype=np.float64) > 4e18: return None` before computing the exact sum. But if the float sum is, say, 1e19 (> M) we return None ✓ correct (true sum > M certainly). If float sum ≤ 4e18, exact sum computed safely ✓ then compared to M ✓.

Alright. Let me also think about whether we should use int64 at all — could use Python ints for small N. Let's just use numpy (assuming available). To be safe, maybe add a fallback to pure Python if numpy isn't available? I'll include a try/except import and a pure-Python path. Pure Python path: 62 iterations * 2e5 = 1.24e7 inner loop operations with big ints — maybe 10 s. Risky but it's a fallback.

Actually, let me reconsider: maybe pure Python is fine if we're clever. Hmm, 62 * 2e5 = 1.24e7 iterations of `for p in P: k = (v//p + 1) >> 1; ...` — each iteration maybe 0.3-0.5 µs → 4-6 s. Too slow probably. But with numpy it's ~0.3 s. I'll write numpy primary with a pure-Python fallback.

Alternatively, we can reduce the number of iterations: since we know v_max ≤ 2 sqrt(M p) + p + 10, and also v_max relates to the answer... Let's just do the analytic hi and binary search ~62 iterations.

Hmm, one more optimization: we could first reduce N by keeping only "useful" products? Not needed.

Let me write the final code.

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    M = int(data[1])
    Ps = data[2:2+n]
    
    try:
        import numpy as np
        P = np.array(Ps, dtype=np.int64)
    except ImportError:
        P = None
    
    pmin = min(int(x) for x in Ps)
    
    hi = max(3*pmin, pmin + 2*isqrt(M*pmin) + 10) + 10
    
    if P is not None:
        KMAX = isqrt(M) + 1
        lim = M // P
        def eval_v(v):
            if v == 0:
                return (0, 0)
            k = (v // P + 1) // 2
            if int(k.max()) >= KMAX:
                return None
            kk = k * k
            if bool(np.any(kk > lim)):
                return None
            terms = kk * P
            if terms.sum(dtype=np.float64) > 4e18:
                return None
            cost = int(terms.sum())
            if cost > M:
                return None
            return (int(k.sum()), cost)
    else:
        Pl = [int(x) for x in Ps]
        def eval_v(v):
            cnt = 0
            cost = 0
            for p in Pl:
                k = (v // p + 1) >> 1
                if k:
                    cnt += k
                    cost += k*k*p
                    if cost > M:
                        return None
            return (cnt, cost)
    
    # ensure hi infeasible
    while eval_v(hi) is not None:
        hi *= 2
    
    lo = 0
    # find largest feasible v in [lo, hi]
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if eval_v(mid) is None:
            hi = mid - 1
        else:
            lo = mid
    cnt, cost = eval_v(lo)
    print(cnt + (M - cost) // (lo + 1))

main()
```

Wait: in the pure-Python fallback, `cost` could accumulate big ints but with early return when > M ✓ fine.

Also `k.max()` on an empty array — n ≥ 1 so not empty ✓.

Edge case: `int(k.max())` for large arrays — fine.

Another potential issue: `v // P` when v is huge (2.83e18) — numpy handles ✓.

Let me double check the binary search: lo starts at 0 (feasible: eval_v(0) = (0,0), cost 0 ≤ M ✓ since M ≥ 1). hi infeasible. Standard loop finds the largest feasible lo ✓.

Let me trace sample 1 through the code: N=3, M=9, P=[4,1,9]. pmin=1. hi = max(3, 1 + 2*isqrt(9)+10) + 10 = max(3, 1+6+10) + 10 = 17+10 = 27. eval_v(27): P=4: q=6, k=3 → 9*4=36 > 9 → infeasible ✓. Binary search finds v_max = 4 (computed earlier) → cnt=3, cost=5 → ans = 3 + (9-5)//5 = 3 + 0 = 3 ✓.

Sample 2: v_max=37 → cnt=53, cost=998 → ans = 53 + 2//38 = 53 ✓.

Let me reconsider the case where M is huge and pmin = 1: hi = max(3, 1 + 2*isqrt(1e18) + 10) + 10 = 2e9 + 21ish. Binary search ~32 iterations ✓.

Everything looks fine. Let me also think about performance of the numpy ops per iteration: `v // P` (int64 division, 2e5 elements, maybe 1 ms), `+1`, `//2`, `k.max()`, `k*k`, `kk > lim`, `np.any`, `terms = kk*P`, float sum, int sum. ~8 passes over 2e5 elements → ~2 ms. Times 62 → 124 ms ✓.

One more consideration on correctness: the KMAX check. KMAX = isqrt(M)+1. If k ≥ KMAX for some i, then k^2 * P_i ≥ KMAX^2 > M (since KMAX^2 > M by definition of isqrt: isqrt(M)^2 ≤ M < (isqrt(M)+1)^2 ✓). So cost ≥ KMAX^2 > M → infeasible ✓. But careful: cost includes only products... yes cost ≥ k_i^2 P_i > M ✓.

And if all k < KMAX, i.e., k ≤ isqrt(M), then kk ≤ isqrt(M)^2 ≤ M ✓ no overflow ✓.

Then `kk > lim` check where lim = M // P: if kk > M//P then kk*P > M ✓ (since kk ≥ M//P + 1 → kk*P ≥ (M//P)*P + P > M - (P-1) + P - ... let me verify: kk*P > M ⟺ kk > M/P ⟺ kk > floor(M/P) for integer kk ✓ [because kk integer: kk > M/P ⟺ kk ≥ floor(M/P)+1 ⟺ kk > floor(M/P)] ✓.

Great.

Also, one thing: `terms.sum(dtype=np.float64) > 4e18` — comparing to a float ✓.

Potential subtle issue: what if all terms are 0 (cost 0)? Then sum = 0 ≤ 4e18 ✓ and cost = 0 ≤ M ✓ → returns (cnt, 0) where cnt might be 0 ✓.

Now, let me reconsider whether the problem might have a subtlety I'm missing: "You can buy any non-negative number of units of each product" — yes, unlimited stock. Cost k^2 P_i. Maximize total units subject to total cost ≤ M. Yes, that's what we solved.

Let me also verify sample 2 answer 53 with our computed greedy: yes ✓.

Let me finalize. One more thought on reading input: the input format is "N M" then "P_1 ... P_N" possibly across lines ✓ handled by split.

Final code:

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); M = int(data[1])
    Ps = data[2:2+n]
    pmin = min(int(x) for x in Ps)
    hi = max(3*pmin, pmin + 2*isqrt(M*pmin) + 10) + 10

    use_np = True
    try:
        import numpy as np
        P = np.array(Ps, dtype=np.int64)
        KMAX = isqrt(M) + 1
        lim = M // P
        def eval_v(v):
            if v <= 0:
                return (0, 0)
            k = (v // P + 1) // 2
            if int(k.max()) >= KMAX:
                return None
            kk = k * k
            if np.any(kk > lim):
                return None
            terms = kk * P
            if terms.sum(dtype=np.float64) > 4e18:
                return None
            cost = int(terms.sum())
            if cost > M:
                return None
            return (int(k.sum()), cost)
    except ImportError:
        use_np = False
        Pl = sorted((int(x) for x in Ps))
        def eval_v(v):
            cnt = 0; cost = 0
            for p in Pl:
                if p > v: break
                k = (v // p + 1) >> 1
                cnt += k
                cost += k*k*p
                if cost > M: return None
            return (cnt, cost)

    while eval_v(hi) is not None:
        hi *= 2
    lo = 0
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if eval_v(mid) is None:
            hi = mid - 1
        else:
            lo = mid
    cnt, cost = eval_v(lo)
    sys.stdout.write(str(cnt + (M - cost) // (lo + 1)) + "\n")

main()
```

Hmm, in the fallback, sorted helps break early ✓.

Wait, there's a potential issue with `while eval_v(hi) is not None: hi *= 2` — if hi overflows int64 in numpy. Given the analytic bound guarantees infeasibility, the loop runs at most once (or zero times). But to be safe against pathological cases, add a cap: if hi > 8e18: break. Let's add that.

Also potential issue: `v // P` with v as Python int > int64 max would raise in NumPy 2. With the cap, fine.

Let me also double check: `int(k.max()) >= KMAX` — for v = 0 we return early ✓ (avoids max on possibly... fine anyway).

I think we're good. Let me also consider: is there any issue with the answer when M - cost and (lo+1) — lo ≥ 0 so lo+1 ≥ 1 ✓.

Let me test mentally with a tricky case: N=2, M=1000000000000000000 (1e18), P = [2000000000, 2000000000]. Then S = 2/2e9 = 1e-9. cost(v) ≈ 2 * v^2/(4*2e9) = v^2/(4e9). Set = 1e18 → v^2 = 4e27 → v = 6.3e13. Let's compute exactly with the formula. pmin = 2e9. hi = max(6e9, 2e9 + 2*isqrt(1e18*2e9)+10)+10 = 2e9 + 2*isqrt(2e27) + ... isqrt(2e27) = sqrt(2e27) ≈ 4.47e13 → hi ≈ 2e9 + 8.94e13 + 10 ≈ 8.94e13 ✓ > v_max ✓.

k_i = (v//2e9 + 1)//2. For v = 6.3e13: v//2e9 = 31500 → k = 15750 → cost = 2 * 15750^2 * 2e9 = 2*2.48e8*2e9 = 9.9e17 ≤ 1e18 ✓ plausible.

Fine.

Now let me reconsider the potential precision issue in the float sum check once more with a concrete worst case: 2e5 terms each exactly 5e12 → total 1e18. Float sum: 5e12 is exactly representable (< 2^53 ≈ 9e15 ✓), and the sum 1e18 is < 2^63 but is it exactly representable in float64? 1e18 = 10^18 = 2^18 * 5^18... 10^18 requires 60 bits of mantissa precision? 10^18 = 2^18 * 5^18; 5^18 ≈ 3.8e12 < 2^42 ✓ so 10^18 is exactly representable ✓. Anyway, summation of 2e5 identical values 5e12: partial sums stay ≤ 1e18, each addition exact if representable... approximate anyway; error bounded by ~1e-16 * 1e18 * 2e5 = 20 in the worst case. Hmm, that's larger than I said before but still ≪ the margin (4e18 threshold vs 1e18 M). The risk: true sum = 1e18 + 1 but float says 1e18 - 20 → we'd compute the exact int sum in that case (since 4e18 threshold not exceeded) and get the right answer ✓. The float check only decides "definitely infeasible" (>4e18) vs "compute exactly". Since the exact path is safe for sums up to ~4e18 + tiny (well within int64), everything's fine ✓.

Actually hold on: if the float sum is ≤ 4e18 but the true sum is like 3.9e18, the int64 sum = 3.9e18 ✓ no overflow, compare > M ✓ fine.

Good.

One more: what if terms has huge values that overflow int64? We've established each term ≤ M ≤ 1e18 ✓ (after the lim check).

I'm fairly confident. Let me write the final solution.

Actually, let me reconsider the fallback path performance and whether to even include it. I'll include it for safety.

Also, minor: in the numpy path, `np.any(kk > lim)` returns np.bool_; use `if np.any(...)` ✓.

Final answer below.

Wait, one more consideration about the binary search loop count: hi up to ~3e18 → about 62 iterations ✓.

Also, I realize we could speed up by first checking a smarter hi. Not needed.

Let me finalize.
</thinking>

Looking at this problem:

**Key insight:** Buying the $j$-th unit of product $i$ costs marginal $(2j-1)P_i$ (since $j^2-(j-1)^2 = 2j-1$). Because each cost function $k^2P_i$ is convex, the minimum cost to buy $T$ units total is exactly the sum of the $T$ smallest marginals.

So I define:
- `cnt(v)` = number of marginals $\le v$ = $\sum_i \lfloor(\lfloor v/P_i\rfloor+1)/2\rfloor$
- `cost(v)` = their sum = $\sum_i P_i k_i^2$

Let $v_{max}$ = largest $v$ with `cost(v) ≤ M`. Then $T_0 = cnt(v_{max})$, $R = M - cost(v_{max})$.

Since $cost(v_{max}+1) > M$ and $cost(v_{max}+1)-cost(v_{max}) = (v_{max}+1)\cdot m$ where $m$ = count of marginals equal to $v_{max}+1$, we get $R < (v_{max}+1)m$, hence $extra=\lfloor R/(v_{max}+1)\rfloor \le m-1$ — so those extra marginals all exist at value $v_{max}+1$ and answer $= T_0 + extra$.

Upper bound for binary search: with $p=\min P_i$, for $v\ge 3p$ we get $cost(v)\ge (v-p)^2/(4p)$, so $hi = \max(3p, p+2\sqrt{Mp}+10)+10$ is guaranteed infeasible (with a safety doubling loop). Overflow is guarded by pre-checks ($k \ge \sqrt{M}+1$ ⟹ infeasible; $k^2 > M/P_i$ ⟹ infeasible), so all array products fit in int64.

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); M = int(data[1])
    Ps = data[2:2+n]
    pmin = min(int(x) for x in Ps)
    hi = max(3*pmin, pmin + 2*isqrt(M*pmin) + 10) + 10

    try:
        import numpy as np
        P = np.array(Ps, dtype=np.int64)
        KMAX = isqrt(M) + 1
        lim = M // P

        def eval_v(v):
            if v <= 0:
                return (0, 0)
            k = (v // P + 1) // 2
            if int(k.max()) >= KMAX:
                return None
            kk = k * k
            if np.any(kk > lim):
                return None
            terms = kk * P
            if terms.sum(dtype=np.float64) > 4e18:
                return None
            cost = int(terms.sum())
            if cost > M:
                return None
            return (int(k.sum()), cost)
    except ImportError:
        Pl = sorted((int(x) for x in Ps))

        def eval_v(v):
            cnt = 0; cost = 0
            for p in Pl:
                if p > v:
                    break
                k = (v // p + 1) >> 1
                cnt += k
                cost += k * k * p
                if cost > M:
                    return None
            return (cnt, cost)

    # make sure hi is infeasible
    tries = 0
    while eval_v(hi) is not None and tries < 200:
        hi *= 2
        tries += 1
        if hi > 8 * 10**18:
            break

    lo = 0  # cost(0) = 0 <= M, feasible
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if eval_v(mid) is None:
            hi = mid - 1
        else:
            lo = mid

    cnt, cost = eval_v(lo)
    ans = cnt + (M - cost) // (lo + 1)
    sys.stdout.write(str(ans) + "\n")

main()
```

**Verification on samples:**

Sample 1 (`3 9 / 4 1 9`): $v_{max}=4$, $cnt=3$, $cost=5$, $R=4$, extra $=4//5=0$ → **3** ✓

Sample 2 (`10 1000 / ...`): $v_{max}=37$, $cnt=53$, $cost=998$, $R=2$, extra $=2//38=0$ → **53** ✓