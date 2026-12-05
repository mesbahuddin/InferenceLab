<thinking>
We need to compute, for query (u,v), the sum over all (N-1)! sequences P of dist(u,v).

Standard approach: For each vertex i ≥ 2, edge i has weight A_i, parent P_i uniformly... Actually P ranges over all sequences with 1 ≤ P_i ≤ i-1. The number of choices for P_i is i-1, total = (N-1)!.

Edge weight A_i contributes A_i * (number of P where the edge from i to P_i lies on path between u and v).

The edge (i, P_i) lies on path between u and v iff exactly one of u,v is in the subtree of i (with respect to tree T(P)), i.e., the cut separates u and v.

Note: subtree of i depends on P for vertices j > i (their parents). Hmm, but vertices j < i: P_j ≤ j-1 < i, so vertices with index < i can't be in subtree of i. So subtree of i consists of i and some subset of vertices > i.

So edge i separates u and v iff exactly one of u,v is in subtree(i). Cases:
- If both u,v > i: then... subtree(i) contains i plus descendants. Edge i is on path iff exactly one of u, v is a descendant of i.
- If u < i < v (or u=i): then u not in subtree(i) always. So the edge is on path iff v is in subtree(i).

Hmm, general approach: Let's think of the probability. Let's compute the expected value times (N-1)!.

Key: The contribution of edge i is A_i * (number of P such that exactly one of u,v in subtree of i).

Let's define for i, with u < v.

Case A: i ≤ u (so i ≤ u < v). Then u not in subtree(i) unless... wait if i ≤ u then u could be in subtree of i. Hmm, u ≥ i. So subtree(i) may contain u and v.

Let's think differently. Standard solution to this problem (AtCoder ABC 336 Ex? Actually this is ABC 348 Ex? Let me recall... "Sum of Distances" ... Hmm). Let me think it's ABC 336 G? Let me just derive.

Let's think about the structure: vertex i's parent P_i is uniform over {1,...,i-1}, and independent across i. Total number of P = prod_{i=2}^N (i-1) = (N-1)!.

The probability that edge i is on the path between u and v: P(edge i on path) = P(exactly one of u,v in subtree(i)).

Subtree of i: vertex i and all j > i whose "ancestor chain" leads through i. Since P_j is uniform among j-1 options, the structure is a random increasing tree (random recursive tree variant). Actually this is exactly a random increasing tree where each new vertex j attaches to a uniformly random earlier vertex.

Key known fact: In a random increasing tree, the path from vertex j to root is determined by P_j, P_{P_j}, etc. The probability that u is an ancestor of v (for u < v): Hmm.

Alternative approach: the edge i is on the path between u and v iff i is a "cut vertex" separating them. Equivalently: WLOG u < v. The path from u to v in the tree... Let's think about a cleaner characterization.

Since it's a tree rooted at 1, edge i is on path(u,v) iff i is a descendant of exactly one of u,v (i.e., i is in subtree(u) XOR subtree(v)). Note i ranges over 2..N (edges). Note "i in subtree(u)" for i ≥ 2 means i is a strict descendant of u or i = u.

Let's define S(i) = 1 if i in subtree(u), and edge i on path iff S(u)... let me define: for vertex w, w is in subtree(x) if w=x or w is descendant of x. Edge i (for i≥2) is on path iff exactly one of "u ∈ subtree(i)" and "v ∈ subtree(i)" holds.

Hmm. Let's think about it as: consider the LCA. Edge i is on path(u,v) iff i is on the path from u to LCA or v to LCA (nonzero length parts).

Alternative known technique: The sum over all P of dist(u,v) = sum over edges i of A_i * count_i, where count_i = number of P where edge i separates u,v.

Let's compute count_i.

Fix i. Vertices with index < i are all outside subtree(i). Vertices with index ≥ i: whether j is in subtree(i) depends on P restricted to indices in [i, N]... Actually depends on P_j for j in [i,N], and recursively.

Hmm, but here's a nice decoupling: Let's think of "for j ≥ i, is j a descendant of i". 

Let's consider a specific structure. Let's define the event E_i(u) = "u ∈ subtree(i)".

Case 1: i > max(u,v) = v (since u<v). Then both u,v not in subtree(i). Contributes 0.

Case 2: u < i ≤ v. Then u ∉ subtree(i) (since u < i). Edge on path iff v ∈ subtree(i).

Case 3: i ≤ u. Both u,v could be in subtree(i). Edge on path iff exactly one of u,v in subtree(i).

Hmm, this is complicated but maybe there's a nicer way: Since the process is "increasing", let's think about the path from v up to the root: v, P_v, P_{P_v}, .... The edge i is on path(u,v) iff i appears... hmm.

Alternative approach: Let's think about the contribution differently. Known result: In a random increasing tree, the answer decomposes nicely. Let me think about the sum.

Total answer = sum over i of A_i * C_i where C_i = #{P: exactly one of u,v ∈ subtree(i)}.

Let's parametrize: Let's think about which "branching" matters. Let's simplify with a different formulation: The set of P is a product over i of choices P_i ∈ [1, i-1].

Let me think about the structure: the path from u to v. Let m = ... Hmm.

Alternative: Let's compute expected distance times (N-1)!.

E[dist(u,v)] = sum_{i} A_i * p_i where p_i = P(edge i on path).

p_i computation:

For i > v: 0.
For u < i ≤ v: p_i = P(v ∈ subtree(i)).
For i ≤ u: p_i = P(exactly one of u,v ∈ subtree(i)).

Note: for i ≤ u, since u ∈ subtree(i) iff u is descendant of i or i=u... Let's handle i = u: edge u is on path iff exactly one of u,v in subtree(u) = {u and descendants}, u is always in subtree(u); v ∈ subtree(u) iff v is descendant of u. So exactly one holds iff v is NOT a descendant of u. p_u = 1 - P(v desc of u).

Hmm, this is getting complex. Let me look for a cleverer characterization.

Think of the reverse process: Consider building the tree by adding vertices 2,3,...,N in order, each attaching to a uniform random earlier vertex. 

Claim: For u < v, vertex v is in subtree(u) with probability 1/u. Let's verify: In random increasing tree, P(v is a child of ... ) Hmm. Known: In a random increasing tree (random recursive tree), the probability that vertex j is a descendant of vertex i... Let's compute for i=1: all vertices are descendants of 1, prob 1 = 1/1. For general: the classic result: P(i is an ancestor of j) = 1/i for i<j? Let's check N=3: vertices 1,2,3. P_2 = 1 always. P_3 ∈ {1,2} each with prob 1/2. Tree options: (1,1): 3's parent is 1; subtree(1)={1,2,3}; subtree(2)={2}. (1,2): 3's parent is 2. subtree(2) = {2,3}. So P(3 ∈ subtree(2)) = 1/2 = 1/2 ✓. P(3 ∈ subtree(1)) = 1 ✓. So conjecture: P(j ∈ subtree(i)) = 1/i for j > i. Hmm, let's double check with N=4, i=2: P(j ∈ subtree(2)) should be 1/2 for j=3,4. Vertex 3 is in subtree(2) with prob 1/2 (P_3 = 2). Given P_3=2, subtree(2) contains 3, and 4 attaches to one of 1,2,3 uniformly: P(4 ∈ subtree(2)) = 2/3. So overall P(4 ∈ subtree(2)) = 1/2 * 2/3 + 1/2 * P(4 ∈ subtree(2) | P_3=1). If P_3=1, subtree(2)={2}, 4 attaches uniformly to 1,2,3, so P = 1/3. Total = 1/2*2/3 + 1/2*1/3 = 1/3+1/6 = 1/2 ✓. 

So indeed P(j ∈ subtree(i)) = 1/i for i<j. This is a known fact (the number of descendants... Actually a known fact: in random recursive tree, P(i is ancestor of j) = 1/i). Proof: consider the order of j among... hmm, there's a nice argument: the set of ancestors of j is determined; consider the relative order... Let's trust it.

Now more: we need joint probabilities like P(both u and v in subtree(i)) etc.

Hmm, key structure: Let's think about "u is an ancestor of v" for u<v: probability 1/u. But we need e.g. for i ≤ u: exactly one of u,v ∈ subtree(i).

Note that if v ∈ subtree(i) with i ≤ u < v: Either u ∈ subtree(i) or not.

Hmm, note that subtree(i) ∩ ... Let's think: the descendants of i form a subtree. If u and v are both descendants of i with u < v... 

Let me think about the event structure more cleverly. Let's define for vertex j ≥ 2, the chain of ancestors. The path from u to v: LCA is some w. dist = sum of A along path.

Alternative approach: Sum over i of A_i * C_i. Let's compute C_i for each of the three cases using known probabilities, but we need joint probabilities:

Case 2 (u < i ≤ v): C_i = (N-1)! * P(v ∈ subtree(i)) = (N-1)! / i.

That's a nice clean formula! Great.

Case 3 (i ≤ u): C_i = (N-1)! * P(exactly one of u, v ∈ subtree(i)).

Hmm. Let's think: For i ≤ u. Consider the random tree restricted to indices ≥ i, plus the parent of i. Note: whether j ≥ i is in subtree(i) depends only on P_k for k in [i, N] (and for j = i, trivially yes). Because the descendants of i are determined by the attachment choices of vertices > i (relative to i's component). Actually careful: the subtree rooted at i is determined by, for each j > i, whether its chain hits i. Since attachments of vertices > i are to vertices < j, uniformly among {1,...,j-1}, the process of "descendant set of i" is: start with {i}, then for j = i+1, ..., N: j joins the set (becomes descendant of i) with probability 1/(j-1) if the current set... hmm, no: j attaches uniformly to one of {1,...,j-1}; j is a descendant of i iff it attaches to a vertex in the current descendant-set of i (which is a subset of {i,...,j-1}), OR j is attached to a descendant of i which then becomes... Right: the descendant set D evolves: D_i = {i}. For j from i+1 to N: j ∈ D iff P_j ∈ D. |D| changes over time. P(P_j ∈ D) = |D|/(j-1) where D is the set before adding j. And if P_j ∈ D, then D grows by 1.

So this is a Pólya-urn-like process. Anyway.

Hmm, we need for each query the sum over i ≤ u of A_i * P(exactly one of u,v ∈ subtree(i)) — that's O(N) per query, too slow with Q up to 2e5.

So we need a smarter decomposition. Let's think again.

Let's reconsider. Sum over i of A_i * [exactly one of u,v in subtree(i)].

Alternative: Note that "exactly one of u,v ∈ subtree(i)" is equivalent to "edge i is on path". Let's think about contributions along the path decomposition.

Let me think about a cleaner formula: Let's use the identity: for the path from u to v, sum over edges. Alternatively, think of it as:

For i, edge i on path(u,v) iff (u is an ancestor-or-self of i) XOR (v is ancestor-or-self of i), for i ≥ 2... wait: edge i is on the path iff exactly one of u,v is in subtree(i). And "u ∈ subtree(i)" iff i is in subtree(u) iff i is a descendant-or-self of u. Yes same thing.

So: p_i = 1[i ∈ subtree(u)] XOR 1[i ∈ subtree(v)].

So E[dist] = (1/(N-1)!) * sum_{i=2}^{N} A_i * [ #{P: i ∈ subtree(u) xor i ∈ subtree(v)} ].

Let f_i(u) = #{P : i ∈ subtree(u)} (count of P where u is an ancestor-or-self of i). Then answer_count_i = f_i(u) + f_i(v) - 2*f_i(u,v) where f_i(u,v) = #{P: i ∈ subtree(u) and i ∈ subtree(v)}.

Hmm, "i ∈ subtree(u) and i ∈ subtree(v)" for u<v means i ∈ subtree(v) and u is ancestor-or-self of i. If i ∈ subtree(v), then the ancestors of i (or self) form a chain including v. u ∈ that chain.

Hmm, this is getting complicated. Let's search memory: This looks like AtCoder ABC 348 Ex? Or ABC 353 Ex? Hmm, "Weighted Tree Query" ... Actually I recall a problem: ABC 336 Ex "Long Sequence"? No.

Let me think: The condition 1 ≤ P_i ≤ i-1 and all (N-1)! sequences, sum of distances over all trees. I believe this is ABC 336 Ex or ARC. Let me just derive a solution.

Let's think about the probability structure more concretely.

For fixed pair u < v, and i ≤ u: P(exactly one of u,v ∈ subtree(i)).

Note: If u ∈ subtree(i) but v ∉ subtree(i): possible. If v ∈ subtree(i) but u ∉ subtree(i): possible (v's subtree containing i but u elsewhere). Hmm wait, i ≤ u < v. If v ∈ subtree(i) then the path from v to i passes through... hmm.

Let's think about the path from v up: v → ... → 1. Let a = the ancestor of v at some level. Actually, let's define: LCA(u,v) = w. Then:
- i ∈ subtree(u) xor i ∈ subtree(v) means i is on path(u,v), i.e., i is on path from u up to (exclusive of w) child of w, or v up to child of w.

Hmm.

Let's take a completely different approach: think of the process forward. Let's think about a simpler equivalent: The tree is a random increasing tree. Equivalently, the path from vertex j to the root: is it related to a uniform random permutation? 

Yes! Known: random increasing tree where vertex j attaches to uniform in [1, j-1] — the parent array (P_2,...,P_N) with P_i uniform in [1,i-1] and independent. The probability of a given parent array is prod 1/(i-1) = 1/(N-1)!.

Now, key: Consider vertex v and its ancestor chain. The chain from v to root: v = j_0, j_1 = P_v, ... The chain visits a strictly decreasing sequence.

Hmm, let's think about the probability that i is on the path between u and v directly. i is on the path iff exactly one of u,v ∈ subtree(i), i.e., exactly one of u, v is a descendant-or-self of i.

Let's think about the structure: Let's condition on i. Consider the process from i onwards. Actually, here's an idea: the events "i ∈ subtree(u)" for i ≤ u depend on the choices P_j for j in [i, ...]. Let's think about a cleaner decoupling:

Lemma: For a ≤ b (a < b), the event "b ∈ subtree(a)" i.e. "a is ancestor-or-self of b" — probability 1/a. Moreover, the structure: Let's think about the "ancestor chain of b": Claim: The ancestor chain of b, in distribution, is like: b, then... Hmm.

Alternative known fact: For random increasing trees, the ancestor chain of vertex b: The set {ancestors of b} — the number of ancestors is related to records. Specifically, consider the sequence b = j_0 > j_1 > ... > j_k = 1 where j_{t+1} = P_{j_t}. Hmm.

Let me consider the reverse view: The path from b to root passes through vertices. Consider the "records" perspective: Define the permutation... Hmm, there's a classical bijection: random increasing tree ↔ ... The parent of b is uniform over [1,b-1]. Given that parent is a, the ancestors of b are a and its ancestors. 

Key claim: the ancestors of b are distributed as: pick a uniformly random subset? Let's compute for b = 3: ancestors chain: with prob 1/2: 3→1 (ancestors {1}), with prob 1/2: 3→2→1 (ancestors {2,1}). So P(2 is ancestor) = 1/2, P(3's parent) uniform. For b=4: parent uniform in {1,2,3}. Ancestors include parent. Hmm.

Let's think about the problem differently, focusing on the sum structure.

Total answer for query (u,v) = sum_{i=2}^{N} A_i * C_i where C_i = #{P: edge i separates u,v}.

Let's compute C_i for each case using the "subtree size" style counting.

Let g_i(x) = #{P : x ∈ subtree(i)} for i ≤ x (i.e., number of P where i is an ancestor-or-self of x). We said this equals (N-1)!/i.

Wait, we should double check: P(x ∈ subtree(i)) = 1/i for x > i, and for x = i it's 1. So g_i(i) = (N-1)!, and g_i(x) = (N-1)!/i for x > i. Hmm interesting, so it only depends on i, not x (for x>i). Nice.

Now for the joint: h_i = #{P : u ∈ subtree(i) and v ∈ subtree(i)}, for i ≤ u < v.

u ∈ subtree(i) and v ∈ subtree(i). Hmm. Equivalently, i is an ancestor-or-self of both u and v, equivalently i is an ancestor-or-self of LCA(u,v)... no wait, i is ancestor-or-self of both u and v iff i is ancestor-or-self of LCA(u,v)? If i is an ancestor-or-self of LCA then it's ancestor of both u and v. Conversely if i is ancestor-or-self of both then i is ancestor-or-self of LCA (since common ancestors are exactly ancestors of LCA). Yes.

Hmm, so we need something involving the LCA distribution. Hmm, but maybe there's a neat product formula.

Let's think: P(u ∈ subtree(i) and v ∈ subtree(i)) for i ≤ u < v.

Think of the process: build the tree by adding vertices in increasing order. Consider the moment when we've added vertices up to some point. Hmm.

Alternative: think of it as: v ∈ subtree(i) with prob 1/i. Given that, what's the conditional probability that u ∈ subtree(i)?

Hmm. Let's compute small case. i=1: both u,v in subtree(1) always. h_1 = (N-1)!. And formula (N-1)!/i = (N-1)! ✓. Then for i=1: C_1 = g(u)+g(v)-2h = (N-1)! + (N-1)! - 2(N-1)! = 0. Indeed edge 1 doesn't exist (i starts at 2). Fine.

Let's compute for general: Claim maybe P(u ∈ subtree(i) and v ∈ subtree(i)) = 1/max? Hmm. Let's compute N=4, i=2, u=2, v=3: P(2 ∈ subtree(2) and 3 ∈ subtree(2)) = P(3 ∈ subtree(2)) = 1/2. So h = (N-1)! * 1/2 = 6 * 1/2 = 3 with (N-1)! = 6 for N=4. And 1/i = 1/2 ✓.

Another: i=2, u=2, v=4, N=4: P(4 ∈ subtree(2)) = 1/2 (computed above), so h_2 = 6 * 1/2 = 3. And C_2 = g_2(2) + g_2(4) - 2 h_2 = 6 + 3 - 6 = 3. Hmm.

Let's directly verify with sample 1: N=3, A_2=1, A_3=1. Query (1,3): answer 3. Edges: i=2: C_2 = #{P: edge 2 separates 1 and 3}. P=(1,1): tree: 1-2, 1-3. Path 1-3 doesn't use edge 2. P=(1,2): 1-2-3, path 1-3 uses edge 2 ✓. So C_2 = 1. Formula: g_2(1)? We need "exactly one of u=1, v=3 in subtree(2)". 1 ∈ subtree(2)? No (subtree(2)={2,...} with indices ≥2). So exactly one holds iff 3 ∈ subtree(2): P = 1/2, times (N-1)! = 2 → 1 ✓.

i=3: 3 ∈ subtree(3) always (yes, self). 1 ∈ subtree(3)? No. So exactly one holds always: C_3 = 2. Total = 1*1 + 1*2 = 3 ✓.

Great, so the formula works. Now the challenge: compute sum_i A_i * C_i efficiently for each query, with C_i computed per case.

Let's define for u < v:

For i in (v, N]: C_i = 0.
For i in (u, v]: 1 ∈ ... wait i > u means u ∉ subtree(i) (since u < i). So C_i = g_i(v) = (N-1)!/i. Note when i = v, g_v(v) = (N-1)! (self). And formula (N-1)!/i would give (N-1)!/v which is wrong for i=v. Careful: For i = v: v ∈ subtree(v) always, so C_v = (N-1)!. For u < i < v: C_i = (N-1)!/i.

So sum over i in [u+1, v-1] of A_i * (N-1)!/i, plus A_v * (N-1)!.

For i ≤ u: C_i = g_i(u) + g_i(v) - 2 h_i(u,v) = (N-1)! + (N-1)!/i - 2 h_i(u,v) for i < u (since u > i gives g_i(u) = (N-1)!/i); for i = u: g_u(u) = (N-1)!.

So we need h_i(u,v) = (N-1)! * P(u,v ∈ subtree(i)).

Let's compute P(u ∈ subtree(i) and v ∈ subtree(i)) for i ≤ u < v.

Think of the process forward: The set D of descendants of i (including i) grows as we add vertices i+1, i+2, ..., N. When we add vertex j, it joins D with probability |D|/(j-1) (attaches to a uniformly random one of j-1 earlier vertices, need it to be in D).

Hmm, we need P(u and v both in D at the end). Hmm.

Alternative approach: symmetry/reversal. Let's think about the probability that both u and v are descendants of i.

Alternative formulation: consider the "attachment" choices as a random mapping. There's a classical result: in a random increasing tree, the ancestor chain of vertex v is: Let's think of it as follows. Let's define the sequence of vertices 1 = a_0 < a_1 < ... hmm.

Different idea: Let's use the "uniform random permutation" representation. Consider the process: build the tree in reverse—remove leaves. Hmm.

Alternatively: think of the tree as generated by: for each i from 2 to N, P_i uniform in [1, i-1]. Then, for a fixed i, the set of descendants of i: Consider the "sub-process". Hmm, let's define the event B = {u, v ∈ subtree(i)} with i ≤ u < v.

Let's compute using the forward process: For j from i+1 to N, define the state (size s of D). j joins with prob s/(j-1). We need u and v both joined.

Alternatively compute via a different decomposition: P(u ∈ subtree(i)) = 1/i. P(v ∈ subtree(i) | u ∈ subtree(i)) = ? Let's compute small case: i=1: = 1. i=2, N=4, u=2, v=3: P = 1/2 (since u=2=i always in subtree). v=4: P(4 ∈ subtree(2)) = 1/2. Hmm, so conditional = 1/2 = 1/u? Let's test i=2, u=3, v=4, N=4: P(3 ∈ subtree(2)) = 1/2. Given 3 ∈ subtree(2), i.e., P_3 = 2, then P(4 ∈ subtree(2)): 4 attaches to uniform in {1,2,3}: in subtree(2) iff attaches to 2 or 3: prob 2/3. So P(both) = 1/2 * 2/3 = 1/3. And formula "1/u * 1/?" Hmm: P(u ∈ sub(i)) = 1/i = 1/2, then P(v ∈ sub(i) | u ∈ sub(i)) = 2/3. Hmm, what's 2/3 in terms of u, i? = 1 - i/u? = 1 - 2/3 = 1/3, no. = (u - i + 1)/(u - i + ... )? Let's guess: given u ∈ subtree(i), the conditional probability that v ∈ subtree(i) equals ... Let's think: given u ∈ subtree(i), the subtree of i behaves like... Hmm. Note that "v ∈ subtree(i)" given "u ∈ subtree(i)": v joins D when added; at that point |D| ≥ ... Hmm.

Let's think about the process differently: consider all vertices > i. For each j > i, the attachment P_j is uniform over [1, j-1]. Decompose: P_j = uniform over [1, i-1] with prob (i-1)/(j-1) [outside D... not necessarily], or P_j uniform over [i, j-1] with prob (j-i)/(j-1). If P_j < i, then j ∉ D. If P_j ≥ i, j ∈ D iff P_j ∈ D.

Hmm, this recursion is on the "D" set which is complex.

Let me look for the intended solution. This is likely AtCoder problem "ABC 336 Ex"? Let me think about the title: "Sum of Tree Distances" maybe from ARC. Hmm. Let's think about the structure of the intended solution: answer = sum_i A_i * C_i. Perhaps there's a neat closed form for C_i.

Let's compute C_i = #{P: exactly one of u,v in subtree(i)} directly for i ≤ u.

Exactly one of u, v ∈ subtree(i). Two subcases:
(a) u ∈ subtree(i), v ∉ subtree(i).
(b) v ∈ subtree(i), u ∉ subtree(i).

Note that if v ∈ subtree(i) then the whole path from v to i lies in subtree of i... and u ∉ subtree(i) means u is not a descendant of i. Hmm.

Hmm, let's think about (b): v ∈ subtree(i) and u ∉ subtree(i), with i ≤ u < v. Since i ≤ u, and v's path to root passes through various vertices. Hmm, so the path from v to i does not pass through u.

Hmm, let's consider the case i = u: then (a): u ∈ subtree(u) always, v ∉ subtree(u): prob 1 - 1/u. (b) impossible since v ∈ subtree(u) implies u ∈ subtree(u). So C_u = (N-1)! (1 - 1/u).

Hmm OK. Let's think about a cleaner way to compute this whole thing. Maybe think about the problem as sum over pairs of vertices?

New idea: Let's think about the expected distance directly in a different way. 

E[dist(u,v)] * (N-1)! = sum_i A_i C_i.

Let's define things in terms of "for each i, C_i" and try to find closed forms:

For i ≤ u: C_i = 2(N-1)! + (N-1)!/i - 2 h_i.

So we need h_i = #{P: i is ancestor-or-self of both u and v}.

Let's compute h_i in general. Since i is ancestor-or-self of both u and v iff i is ancestor-or-self of LCA(u,v). Hmm. But maybe there's a direct combinatorial count.

Let's think of counting parent-arrays P such that i is an ancestor of both u and v (i ≤ u < v).

Let me think of it as: the path from v to the root includes u's... hmm, no. Let's think: i ancestor-or-self of u and v means: both u and v have i as an ancestor-or-self. 

Alternative: think of the tree restricted to the "chain" structure. Let's count directly: The number of P arrays such that i is an ancestor of u AND i is an ancestor of v.

Total = (N-1)!. Each P_i for i in [2,N] chosen from i-1 options.

Hmm, let's think about it in terms of the process. Let's use the forward process: vertices added in order. D = descendant set of i.

Claim: Given i fixed, consider the process for j = i+1..N. Let me think about the "conditional structure". Actually here's a thought: Let's define for each j > i, the event that j ∈ D. Let's think about the last vertex added, etc. Hmm.

Alternative approach: think of the reverse: remove vertices N, N-1, ..., i+1 one at a time... hmm, that's the same.

Let me think about a cleaner known result: In a random increasing tree, consider the set of ancestors of a vertex v (including v itself): A(v) = {v, P_v, P_{P_v}, ..., 1}. Claim: given v, the set A(v) minus {1}... Hmm, let's compute for v=4, N large: P_4 uniform in {1,2,3}. If P_4 = 3 (prob 1/3), then A(4) = {4,3,P_3,...} where P_3 ∈{1,2}. Etc. 

Let me think about the following classical result: For the random increasing tree, the path from v to the root, read from the root: it's distributed as ... Consider "records": Let me think of the sequence of vertices attached in a "continuous-time" embedding.

Hmm, let's try yet another approach: think about what we need:

h_i = (N-1)! * P(i anc-or-self of u and v).

We can compute P(both) = P(u ∈ sub(i)) * P(v ∈ sub(i) | u ∈ sub(i)).

Let's compute the conditional probability by conditioning on the structure between i and u. Hmm.

Let's think about the following: define the subtree of i. Within the subtree of i, the structure is like a random increasing tree on the descendant set? Given that u ∈ subtree(i), what's the probability that v ∈ subtree(i)?

Let's compute for i=2, u=3, v=4, N=4: we got 2/3. Let's also compute i=2, u=3, v=4, N=5 to detect pattern. Hmm, hard by hand.

Let's think theoretically. Given i ≤ u < v. Let's think about the process. When we add vertices i+1, ..., N one by one, each attaches uniformly to one of the previous. Consider the set D_t of descendants of i among {i,...,t}. 

Key: The attachment of j to something in [1,i-1] is "failure". Attachment to something in [i, j-1] \ D is "failure". Attachment to D is "success" and adds j.

Let's think about the size s_t = |D_t|. We have s_i = 1. Transition: s_{t+1} = s_t + 1 with prob s_t/t, else s_t.

So s evolves as a Pólya urn starting with 1 ball out of t "urn slots". Actually, this is exactly a Pólya urn where each step: with prob s_t/t add a new ball.

Hmm, we want P(u ∈ D and v ∈ D) = P(u gets added) * P(v gets added | u got added). But the urn trajectory is complex.

Alternatively: P(both u,v ∈ D_N) — maybe there's a neat formula like (N-1)!... Let's use the urn: P(u ∈ D) = 1/i (known). Let's verify with urn: P(vertex j ∈ D) — by symmetry/exchangeability: The Pólya urn here: at each step t (from i to N-1), success prob s_t/t. Known result: the sequence of "successes" is exchangeable! Indeed, Pólya urn sequences are exchangeable. So the probability that vertex j (for j > i) ∈ D equals the probability of success at step i (i.e., first step) = s_i/i = 1/i ✓. And exchangeability means the probability of any particular pattern of successes/failures among positions i+1..N depends only on the number of successes.

So P(j ∈ D) = 1/i for all j > i, and for any two positions j < j' both > i: P(both in D) = P(success at first two steps) = (1/i) * (2/(i+1)).

Wait, that's the Pólya urn: first step: prob 1/i; second step: prob 2/(i+1). So P(u ∈ D and v ∈ D) = (1/i)(2/(i+1)) for i < u < v?? But hold on — for u = i, "u ∈ D" is automatic, so the formula differs. Let's check: i=2, u=3, v=4, N=4: formula gives (1/2)(2/3) = 1/3 ✓ (matches our earlier computation of 1/3!). 

And i=2, u=2, v=3: P = P(3 ∈ D) = 1/2 ✓ (since u=i auto).

Great. So for i < u < v: h_i = (N-1)! * (1/i) * (2/(i+1)) = 2 (N-1)!/(i(i+1)).

Hmm wait, but is exchangeability giving exactly this? Let's double check the Pólya urn: urn with 1 ball labeled "success" initially... Hmm, let me re-derive. D starts as {i} (size 1). Vertex j (j from i+1) attaches uniformly to one of {1, ..., j-1} vertices; total j-1 vertices; |D| = s_j (current size before adding j). So P(j ∈ D) = s/(j-1). If yes, s increases by 1; else unchanged. So this is: at step with denominator (j-1), success probability s/(j-1). This is the Pólya urn with initial configuration... Let's map: steps j-1 = i, i+1, ..., N-1, i.e., denominators i, i+1, ..., N-1. Initially s=1. So step with denominator d has success prob s/d. This is exactly the standard Pólya urn where the number of "successes" among steps i..N-1 is exchangeable, and P(k successes out of m) is uniform over k? Let's verify: m steps, denominators i..i+m-1, s starts at 1. P(no successes) = prod_{d=i}^{i+m-1} (1 - 1/d)... hmm, careful: success prob at step with denominator d is s/d, failure (d-s)/d. With s=1: failure prob (d-1)/d. Product over d = i..i+m-1 of (d-1)/d = (i-1)/(i+m-1). Hmm, P(all failures) = (i-1)/(i+m-1). P(success at step 1 then all failures) = (1/i) * prod_{d=i+1}^{i+m-1} (d-1)/d = (1/i)*(i/(i+m-1)) = 1/(i+m-1). Hmm, and P(failure first then success at step 2): ((i-1)/i)*(1/(i+1)) = (i-1)/(i(i+1)). These differ, so not exchangeable? Let me recheck.

Hmm, Pólya urn exchangeability: classic Pólya urn: urn has a black and white ball; draw a ball, replace it along with another of same color. Then the sequence of colors is exchangeable. Here: state s = number of "D-balls". Step: draw a ball uniformly from {1..j-1} "slots"? Hmm, the correspondence isn't the classic Pólya urn directly.

Let me recompute. Actually let's reconsider: the denominators increase while the numerator increases only on success. Classic Pólya urn exchangeability: consider urn with balls; at each step add a ball of the drawn color. Here: think of each vertex j ∈ [1, N-1] hmm.

Let me redo the computation carefully. Vertices 1..i-1 are non-descendants (fixed). D = {i}, s = 1. Vertex i+1 attaches to uniform over {1,...,i} = i options. Success (attach to i) prob 1/i. If success, s = 2.

Vertex i+2 attaches uniformly over {1,...,i+1}, i+1 options. Success prob = s/(i+1) where s is current size.

So denominators: i, i+1, i+2, ..., N-1 for vertices i+1,...,N.

Let's compute P(vertex i+1 ∈ D and vertex i+2 ∈ D) = (1/i)(2/(i+1)).
P(i+1 ∈ D, i+2 ∉ D) = (1/i)(1 - 2/(i+1)) = (1/i)((i-1)/(i+1)).
P(i+1 ∉ D, i+2 ∈ D) = ((i-1)/i)(1/(i+1)).
So indeed not exchangeable: (i-1)/(i(i+1)) vs (1/i)(i-1)/(i+1) = (i-1)/(i(i+1)). Oh wait, they're equal! (1/i)*(i-1)/(i+1) = (i-1)/(i(i+1)) and ((i-1)/i)*(1/(i+1)) = (i-1)/(i(i+1)). Equal! Great, I made an arithmetic error before. So exchangeable. Good.

And P(first step success then all fail): (1/i) * prod_{d=i+1}^{i+m-1} (1 - 1/d) where at step with denominator d, s=2 so failure prob (d-2)/d. Let me redo: prod_{d=i+1}^{i+m-1} (d-2)/d. For d = i+1: (i-1)/(i+1); ... This should equal P(exactly 1 success at position 1) which by exchangeability = P(#successes = 1)/m.

OK so exchangeability holds: P(any specific set of k positions among the m all being successes) = P(k successes). And P(k successes) = prod_{t=0}^{k-1}(1+t)/(i+t) / C(m,k)... let's just directly: P(first k positions success) = prod_{t=0}^{k-1} (1+t)/(i+t).

So P(u ∈ D and v ∈ D) for i < u < v = (1/i)(2/(i+1)) regardless of which positions u,v are (as long as both > i). 

So h_i = (N-1)! * 2/(i(i+1)) for i < u < v.

Hmm wait, but we also need to double check: does D's growth depend only on i? Yes — the descendant set of i is determined by attachments of vertices > i.

Also note: the probability that i ∈ subtree(u) means u is ancestor-or-self of i, i.e., i ∈ D_u where D_u is the descendant set of u. Fine.

Now let's assemble. For query (u,v), u<v:

Answer = sum_{i=2}^{N} A_i * C_i / ... careful, C_i is a count; let's work with counts (multiply probabilities by (N-1)!). Let M = (N-1)!.

Case i > v: 0.
Case u < i < v: C_i = M/i.
Case i = v: C_i = M.
Case i = u: C_i = M(1 - 1/u) [exactly one of u,v in subtree(u): u always in, v in w.p. 1/u].
Case i < u: C_i = [u ∈ sub(i) xor v ∈ sub(i)] count = M*(1/i) + M*(2/(i(i+1))) - 2*M*2/(i(i+1))... 

wait let's be careful: C_i = #{u ∈ sub(i)} + #{v ∈ sub(i)} - 2#{both} = M/i + M/i - 2*M*2/(i(i+1)) = M[2/i - 4/(i(i+1))].

Let me double check with a simple case. Hmm, wait: for i < u, #{u ∈ sub(i)}: u > i so it's M * P(u ∈ sub(i)) = M/i ✓. #{v ∈ sub(i)} = M/i ✓. #{both} = M * (1/i)(2/(i+1)) ✓.

So C_i = M[2/i - 4/(i(i+1))] = M * [2(i+1) - 4]/(i(i+1)) = M * (2i - 2)/(i(i+1)) = 2M(i-1)/(i(i+1)).

Sanity check: i=1 would give 0 ✓ (no edge 1 anyway).

Let's sanity check with a small example. Take N=3, u=1, v=2? Constraint says 1 ≤ u < v ≤ N. Let's take query (1,2) with N=3: 
- i=2: i = v → C_2 = M = 2. Check: P=(1,1): edge 2 is 1-2, path 1-2 uses it ✓. P=(1,2): edge 2 is 2-1, uses it ✓. So C_2 = 2 ✓.
- i=3 > v=2: 0 ✓.
Total for A_2=1, A_3=1: 1*2 = 2 ✓ matches sample.

Query (1,3) with N=3: 
- i=2: u=1 < i=2 < v=3 → C_2 = M/2 = 1 ✓ (computed earlier).
- i=3 = v → C_3 = M = 2 ✓.
Total = 1*1 + 1*2 = 3 ✓.

Another check: query (2,3), N=3:
- i=2 = u → C_2 = M(1 - 1/2) = 2*(1/2) = 1. Check: P=(1,1): subtree(2) = {2}, 3 ∉ subtree(2) → exactly one → edge 2 on path 2-3? Tree: 1-2, 1-3. Path 2→3 = 2-1-3 uses edge 2 ✓. P=(1,2): tree 1-2-3, path 2→3 uses edge 2 ✓. So C_2 = 2, but formula says 1. Contradiction!

Let me recheck. For i = u = 2, v = 3: edge 2 is on path(2,3) iff exactly one of {2, 3} ∈ subtree(2). 2 ∈ subtree(2) always. 3 ∈ subtree(2)? For P=(1,1): 3's parent is 1, so subtree(2) = {2}. For P=(1,2): 3's parent is 2, subtree(2) = {2,3}. So exactly one of {2,3} ∈ subtree(2): P=(1,1): 2 ∈ yes, 3 ∈ no → exactly one ✓. P=(1,2): 2 ∈ yes, 3 ∈ yes → NOT exactly one. 

But wait, edge 2 in the second case is 2-1 and path from 2 to 3 is 2-1-3, which uses edge 2! So my characterization "edge i on path(u,v) iff exactly one of u,v ∈ subtree(i)" — let's re-derive. Edge i connects i to P_i. The edge is on the path iff removing it disconnects u and v, i.e., iff exactly one of u,v is in the component containing i after removal. The component containing i after removing edge (i, P_i) is exactly subtree(i) (since tree rooted at 1, removing edge i-P_i, the component containing i is the subtree rooted at i). So edge on path iff exactly one of u, v ∈ subtree(i). For P=(1,2): subtree(2) = {2,3}, both 2 and 3 are in it, so edge 2 should NOT be on the path. But the path from 2 to 3: 2's parent is 1, 3's parent is 2. Path is 2-1, 1-3, so 2-1 uses edge (1,2) which is edge 2 (weight A_2), and 1-3 uses edge (2,3) = edge 3. Oh! I conflated: edge i is the edge between i and P_i. In case P=(1,2), edge 2 = between vertex 2 and vertex 1. subtree(2) = {2,3}. Edge 2 on path(2,3)? The path is 2 - 1 - 3. Edge 2 connects 2 and 1, and it IS on the path. But exactly one of {u,v} = {2,3} in subtree(2) = {2,3} → both are in → my criterion says not on path. Contradiction!

Ah, I see the error: the criterion "edge i on path iff exactly one of u,v in subtree(i)" is for the edge from P_i to i where we consider the subtree of the CHILD i. That's right: edge (i, P_i) is on the path iff exactly one of u,v ∈ subtree(i). Here i=2, subtree(2) = {2,3}, u=2, v=3: both in subtree(2). But the edge (2,1) — is it on the path from 2 to 3? Path from 2 to 3: 2 → 1 (via P_2 = 1) → 3 (via P_3 = 2). So edges used: (2,1) and (3,2). Edge (2,1) = edge indexed 2. Hmm, and subtree(2) = {2,3}: both endpoints u=2 and v=3 are in subtree(2)? Then removing edge (2,1) — does it disconnect 2 and 3? After removing edge (2,1), the component containing 2 = {2, 3} (since 3 attaches to 2). So 2 and 3 are still connected → edge not needed. But the path 2-1-3 uses edge (2,1)?? Wait, no! If 3's parent is 2, then the path from 2 to 3 is just the edge (2,3) directly, not 2-1-3. Let me recheck: P = (P_2, P_3) = (1, 2). So P_2 = 1, P_3 = 2. Tree: 1 - 2 (edge 2), 2 - 3 (edge 3). Path from 2 to 3: just edge 3. So edge 2 not on path ✓. I made an error above. Great, criterion holds.

So for query (2,3), N=3: i=2=u: exactly one of {2,3} ∈ subtree(2). subtree(2) = {2} or {2,3}. P=(1,1) (P_2=1, P_3=1): subtree(2)={2}: exactly one ✓. P=(1,2): subtree(2) = {2,3}: both, ✗. So C_2 = 1 ✓ formula.
- i=3 = v: C_3 = M = 2. Edge 3 connects 3 to P_3 ∈ {1,2}. subtree(3) = {3} always. Exactly one of {2,3} ∈ subtree(3): 3 ∈ yes, 2 ∈ no → always ✓. C_3 = 2 ✓.
Total distance for query (2,3) = A_2*1 + A_3*2 = with A=(1,1): 3.

Let's verify by hand: P=(1,1): tree 1-2, 1-3, dist(2,3) = 1+1 = 2. P=(1,2): tree 1-2-3, dist = 1. Sum = 3 ✓.

Great, the formula seems right. Let's also double check case i<u formula with a concrete example. Take N=4, u=2, v=3, i=... we need i < u = 2, so i=1 which doesn't exist. Take u=2, v=4, i=... i<2 → i=1, no. Hmm. Let's take N=5, u=3, v=4, and check i=2: formula C_2 = 2M(i-1)/(i(i+1)) with i=2: 2M(1)/(2*3) = M/3. M = 4! = 24. So C_2 = 8. Let's verify by direct reasoning: P(exactly one of 3,4 ∈ subtree(2)) = P(3 ∈ D) xor P(4 ∈ D)... Since D ⊇ {2}, and events: 3 ∈ D iff P_3 = 2 (prob 1/2). 4 ∈ D iff P_4 ∈ D. Cases: P_3 = 2 (prob 1/2): then 3 ∈ D. 4 ∈ D iff P_4 ∈ {2,3}: prob 2/3. So exactly one = P(3∈D) - P(both) = 1/2 - (1/2)(2/3) = 1/2 - 1/3 = 1/6. So C_2 = 24/6 = 4? But formula gave M/3 = 8. Let me recompute formula: C_i = M[2/i - 4/(i(i+1))] with i=2: 2/2 - 4/(2*3) = 1 - 2/3 = 1/3. So C_2 = 24/3 = 8, but direct computation gives 24 * 1/6 = 4.

Hmm, discrepancy. Let me recheck. C_i = #{u ∈ sub(i)} + #{v ∈ sub(i)} - 2#{both}? No! The XOR count = #{exactly one} = #{u ∈ sub} + #{v ∈ sub} - 2*#{both}. That's correct for XOR of indicator counts. Hmm, #{u ∈ sub(i)} = #{P: u ∈ sub(i)}. For i=2, u=3: #{3 ∈ D_2} = 24 * 1/2 = 12. #{4 ∈ D_2} = 24 * 1/2 = 12. #{both} = 24 * P(both) = 24 * (1/2 * 2/3) = 24/3 = 8. XOR = 12 + 12 - 2*8 = 4 ✓ matches direct computation. But my formula gave 2/i - 4/(i(i+1)) = 1 - 4/6 = 1/3 → 8. Error: 2*#{both} = 2 * M * 2/(i(i+1)) = 4M/(i(i+1)) = 4*24/6 = 16. And M/i + M/i = 12+12 = 24. 24 - 16 = 8. Hmm, but #{both} should be 8 and 2*8 = 16, and 24 - 16 = 8?? But direct says XOR count = 4. Let me recompute: #{u ∈ sub} + #{v ∈ sub} = 12 + 12 = 24. 2*#{both} = 16. 24 - 16 = 8. But direct computation: XOR probability = 1/6, count = 4. Contradiction!

Let's recompute: P(u ∈ sub) = 1/2, P(v ∈ sub) = 1/2, P(both) = 1/3 (1/2 * 2/3 = 1/3). XOR = 1/2 + 1/2 - 2*(1/3) = 1 - 2/3 = 1/3. Hmm, so XOR prob = 1/3, not 1/6! Let me recompute the direct: P(3∈D) - P(both) = 1/2 - 1/3 = 1/6 = P(3 in, 4 out). P(4 in, 3 out) = P(4∈D) - P(both) = 1/2 - 1/3 = 1/6. Total XOR = 1/6 + 1/6 = 1/3 ✓. I forgot the other case. Good, so XOR = 1/3, count = 8 ✓ consistent with the formula. 

So formula: for i < u: C_i = M[2/i - 4/(i(i+1))] = 2M(i-1)/(i(i+1)).

Let me double-check: 2/i - 4/(i(i+1)) = [2(i+1) - 4]/(i(i+1)) = (2i - 2)/(i(i+1)) ✓.

Now also i = u: C_u = M(1 - 1/u). Let's also double check with formula pattern: is there a unified formula? For i = u: C = M(1 - 1/u) = M(u-1)/u. Hmm, for i < u: 2M(i-1)/(i(i+1)). At i = u-1... not directly comparable.

And i = v: C_v = M. And u < i < v: C_i = M/i.

Hmm wait, for i = u the formula "C_u = M(1 - 1/u)" — let's double check with u=2: C_2 = M/2. Example: N=3, u=2, v=3: C_2 = 2/2 = 1 ✓ (computed earlier).

Let's also verify a case with i < u properly. Let's do N=5, u=3, v=4, i=2 → C_2 = 8 (computed). Fine.

Let's now verify sample 3 partially? That's heavy. Let's instead just trust and construct the algorithm, then maybe mentally test sample 3 query "3 8"? That's 9 vertices, 8 A-values. Hmm, hard by hand. Let's think about whether the derivation is fully correct, then implement and reason about correctness.

Hmm wait, one more check: the case u < i < v: C_i = M/i. Let's verify: exactly one of {u,v} ∈ subtree(i). u < i so u ∉ subtree(i) ✓ (subtree(i) ⊆ {i,...,N}). v > i: P(v ∈ sub(i)) = 1/i. So count = M/i ✓.

And i = v: C_v = M since v ∈ subtree(v) always and u < v ∉ subtree(v) ✓.

So the total answer:

Answer(u,v) = M * [ sum_{i=u+1}^{v-1} A_i / i ] + A_v * M + A_u * M * (u-1)/u + sum_{i=2}^{u-1} A_i * 2(i-1)/(i(i+1))

Wait, careful: for i = u we use the special formula M(u-1)/u, and for i < u use 2M(i-1)/(i(i+1)). For i in (u, v): M/i, and i = v: M.

Hmm, but hold on: is the case i = u consistent with "i < u" formula? At i = u the "i<u" formula would give 2M(u-1)/(u(u+1)), but correct is M(u-1)/u. Different. And is i=v case consistent with "u<i<v" formula? At i=v: correct M vs M/v. Different.

Hmm, wait. Let me double check the i=u case more carefully. For i = u: exactly one of {u, v} ∈ subtree(u). u ∈ subtree(u) always. So exactly one ⟺ v ∉ subtree(u). P(v ∈ sub(u)) = 1/u. So count = M(1 - 1/u) ✓.

Now, let's restructure to compute in O(1) or O(log) per query with prefix sums:

Define arrays (mod p = 998244353):
- inv[i] = modular inverse of i.
- S1[k] = sum_{i=2}^{k} A_i * inv[i] (prefix sums).
- S2[k] = sum_{i=2}^{k} A_i * 2(i-1) * inv[i] * inv[i+1] (prefix sums).

Then:
Answer(u,v) = M * [ A_v + A_u * (u-1)/u + (S1[v-1] - S1[u]) + S2[u-1] ] mod p.

Where S1[v-1] - S1[u] = sum_{i=u+1}^{v-1} A_i/i, and S2[u-1] = sum_{i=2}^{u-1} A_i*2(i-1)/(i(i+1)).

Let me double check the ranges: i from 2 to N. For i < u: use S2 formula. For i = u: special. For u < i < v: S1. For i = v: A_v. For i > v: 0. ✓.

Let's verify sample 1: N=3, A_2=1, A_3=1, M = 2! = 2.
Query (1,2): u=1, v=2. S2[u-1] = S2[0] = 0 (empty). A_u * (u-1)/u = A_1 * 0 = 0 (u=1, treat A_1 = 0 and (u-1)/u = 0). S1[v-1] - S1[u] = S1[1] - S1[1] = 0. A_v = A_2 = 1. Total = M * [1 + 0 + 0 + 0] = 2 ✓.
Query (1,3): u=1, v=3. A_v = A_3 = 1. S1[v-1]-S1[u] = S1[2] - S1[1] = A_2/2 = 1/2. S2[0] = 0. A_u term 0. Total = M*[1 + 1/2] = 2 * 3/2 = 3 ✓.

Sample 2: N=2, A_2 = 100, M = 1! = 1. Query (1,2): A_v = 100, others 0 → 100 ✓.

Now let's sanity check sample 3 with a quick mental/paper computation? That's a lot of modular arithmetic; hard. Let's instead double-check the derivation once more with a brute-force-style reasoning on a slightly bigger case, or trust it.

Actually, let me re-derive the key probability P(i is ancestor-or-self of both u and v) = (1/i)(2/(i+1)) more carefully, using the exchangeability argument, and confirm the Pólya-urn-like process.

Setup: fixed i. Descendant set D of i, determined by attachments P_j for j > i. Process: D = {i}. For j = i+1..N: P_j uniform over [1, j-1]; j ∈ D iff P_j ∈ D.

At step j, |D| = s (current, before adding j), and P(j ∈ D) = s/(j-1).

Let's verify exchangeability: claim P(the set of successes among steps is any particular subset of given size k has same probability). We computed for the first two steps they agree. In general, for a sequence of steps with denominators d_1 = i < d_2 = i+1 < ... and s starting at 1, incrementing by 1 on success: Consider a success pattern with successes at positions p_1 < p_2 < ... < p_k. Probability = prod over the pattern: at step t, if success, s_t/d_t where s_t = 1 + (number of successes before t). So probability = prod_{r=1}^{k} (r / d_{p_r}) * prod over failures ((d_t - s_t)/d_t). The failure terms depend on the positions of failures too. Hmm, so the exchangeability isn't obvious from this. Let's verify more carefully with a 3-step example.

Denominators: d1 = i, d2 = i+1, d3 = i+2. s0 = 1.

P(success at 1,2,3) = (1/i)(2/(i+1))(3/(i+2)).
P(success at 1,2, fail 3) = (1/i)(2/(i+1))(1 - 3/(i+2)) = (1/i)(2/(i+1))((i-1)/(i+2)).
P(success 1, fail 2, success 3): after success at 1, s=2. Fail at 2: prob 1 - 2/(i+1) = (i-1)/(i+1). Then s=2, success at 3: 2/(i+2). So = (1/i)((i-1)/(i+1))(2/(i+2)).
Compare with P(success 1,2, fail 3) = (1/i)(2/(i+1))((i-1)/(i+2)) = (1/i)*2*(i-1)/((i+1)(i+2)).
P(success 1, fail 2, success 3) = (1/i)(i-1)*2/((i+1)(i+2)) ✓ same.
P(fail 1, success 2, success 3): fail 1: (i-1)/i, s=1. success 2: 1/(i+1), s=2. success 3: 2/(i+2). = (i-1)/i * 1/(i+1) * 2/(i+2) ✓ same.
P(success 1, fail 2, fail 3) = (1/i)((i-1)/(i+1))(2 - ... ): after fail at 2, s = 2? No: s after success at 1 is 2; fail at 2 keeps s=2; then success at 3 has prob 2/(i+2) — consistent with above. Fail at 3: (i+2-2)/(i+2) = i/(i+2). So P(success 1, fail 2, fail 3) = (1/i)((i-1)/(i+1))(i/(i+2)).

So the count of successes determines: for 2 successes: P = (1/i)(2/(i+1)) * (something involving the third step)... but the patterns with 2 successes among 3 steps: probability = (1/i)(2/(i+1)) * (1 - 3/(i+2)) = (1/i)(2/(i+1))(i-1)/(i+2) for each. Indeed all three patterns with exactly 2 successes gave the same value ✓ (we computed all three: success12fail3, success1fail2success3, fail1success2success3 — all equal). And 3 successes: (1/i)(2/(i+1))(3/(i+2)).

Hmm, but is it true in general (for arbitrary position patterns and arbitrary numbers)? The exchangeability here: This is the classic Pólya urn sequence which is exchangeable. Let me think again: The process: at step t (denominator d_t = i + t - 1), success prob s/d_t. Equivalently: think of "balls": at each step, we choose uniformly among d_t objects (vertices 1..d_t). Success = choosing one of the s current members of D. Hmm.

Classic equivalence: Pólya's urn: start with 1 ball; at each step, draw a ball with probability proportional... Hmm, here's the standard: The "successes" indicator sequence X_1, X_2, ... with P(X_t = 1 | history) = s_t/d_t where d_t = t + c (deterministic increasing). Claim: exchangeable. Proof sketch: P(pattern) = prod_t [ (s_t + (X_t - s_t)*?) ]. Hmm, let's just compute the general formula.

Let's define the process: after t steps, s_t = 1 + K_t where K_t = number of successes among first t steps. Then:
P(X_1 = x_1, ..., X_m = x_m) = prod_{t=1}^m [ (1 + K_{t-1} + (x_t - 1)*(?)) ] hmm. If x_t = 1: factor (1 + K_{t-1})/d_t. If x_t = 0: factor (d_t - 1 - K_{t-1})/d_t.

So P = prod_{t: x_t=1} (1 + K_{t-1}) / d_t * prod_{t: x_t=0} (d_t - 1 - K_{t-1}) / d_t.

Now, note that d_t - 1 - K_{t-1} = (i + t - 1) - 1 - K_{t-1} = i + t - 2 - K_{t-1}. And 1 + K_{t-1} = s_{t-1}.

Hmm, the failure factors: with total number of failures F = m - K_m... The product of failure factors depends on the specific positions. Let's test whether the total is symmetric. Consider m=2: 
- pattern (1,1): (1/i)(2/(i+1)).
- pattern (1,0): (1/i)((i+1) - 1 - 1)/(i+1) = (1/i)(i-1)/(i+1).
- pattern (0,1): ((i-1)/i)(1/(i+1)).
- pattern (0,0): ((i-1)/i)(i/(i+1)) = (i-1)/(i+1).
Check: (1,0) → (i-1)/(i(i+1)); (0,1) → (i-1)/(i(i+1)) ✓ equal.

m=3 verified above for the 2-success patterns; let's check the 1-success and 0-success patterns:
- pattern (1,0,0): (1/i)((i-1)/(i+1))((i+2)-1-2)/(i+2) = (1/i)((i-1)/(i+1))(i/(i+2)) = (i-1)/(i(i+2))·... let's compute: (1/i) * (i-1)/(i+1) * i/(i+2) = (i-1)/((i+1)(i+2)).
- pattern (0,1,0): (i-1)/i * (1/(i+1)) * ((i+2) - 1 - 1)/(i+2) = (i-1)/i * 1/(i+1) * i/(i+2) = (i-1)/((i+1)(i+2)) ✓.
- pattern (0,0,1): (i-1)/i * (i+1-1-1)/(i+1) * 2/(i+2) = (i-1)/i * (i-1)/(i+1) * 2/(i+2) = 2(i-1)^2/(i(i+1)(i+2)). 

Hmm! That's different from (i-1)/((i+1)(i+2)). Let me recompute. Pattern (0,0,1): X_1 = 0: factor (d_1 - 1 - K_0)/d_1 = (i - 1 - 0)/i = (i-1)/i. s stays 1. X_2 = 0: factor (d_2 - 1 - K_1)/d_2 = ((i+1) - 1 - 0)/(i+1) = i/(i+1). s stays 1. X_3 = 1: factor (1 + K_2)/d_3 = 1/(i+2). 

I made an error: after two failures, s = 1 (not 2), so success factor is 1/(i+2), not 2/(i+2). Let me redo: (i-1)/i * i/(i+1) * 1/(i+2) = (i-1)/((i+1)(i+2)) ✓ matches. 

I previously messed up "fail at 2 then success at 3 has prob 2/(i+2)" — that was for pattern (1,0,1) where after success at 1 and failure at 2, s = 2 ✓ (that one was right).

Good. So exchangeability holds (this is the standard Pólya urn / Fibonacci-type). Let me convince myself generally: This is equivalent to: the sequence of X's where P(X_t = 1|hist) = s/d_t with d_t = i+t-1 and s = 1 + successes. Equivalent to a sampling-with-replacement scheme: Consider sampling uniformly at random from... Hmm, actually this is the classic "Pólya urn with immigration" or the "Fibonacci" scheme. Known result: P(exactly K successes in m steps) = ? 

Anyway, for our purposes we only need P(both u,v ∈ D) for two specific positions, and we've verified the 2-position case gives (1/i)(2/(i+1)) regardless of positions (verified for positions 1&2 among first 3 steps, and position patterns). Let's verify generally: P(X_p = 1, X_q = 1, others arbitrary)? Hmm, we need only that P(X_p=1 and X_q=1) = (1/i)(2/(i+1)) for any p<q, marginalizing over the rest. 

Actually, we can verify directly for our specific case: P(u ∈ D and v ∈ D) where i < u < v. Hmm, using the process: the events for j between... Let's verify with the specific numbers: i=2, u=3, v=4, N=4 (only 2 steps): (1/2)(2/3) = 1/3 ✓ matches direct computation. 

Another check: i=2, u=3, v=4, N=5: P(3 ∈ D and 4 ∈ D). Direct: P_3 = 2 with prob 1/2 → then D = {2,3}. Then vertex 4 attaches uniformly over {1,2,3}: prob 2/3 in D. Then D = {2,3,4} or {2,3}. Then vertex 5 attaches uniformly over {1,2,3,4}: if 4 ∈ D then D includes 4 (4 ∈ D already). So P(3∈D and 4∈D) = 1/2 * 2/3 = 1/3 ✓ matches formula (1/2)(2/3).

Another: i=2, u=4, v=5, N=5: formula gives (1/2)(2/3) = 1/3. Direct: D_2 grows. Need 4,5 ∈ D. Let's enumerate: P_3 ∈ {1,2}, P_4 ∈ {1,2,3}, P_5 ∈ {1,2,3,4}. Total 2*3*4 = 24 combos. Count those with 4 ∈ D and 5 ∈ D.
Case P_3 = 2 (D = {2,3}): 
  - P_4 = 2 or 3 → 4 ∈ D, D={2,3,4} (prob-wise 2 of 3 options). Then 5 ∈ D iff P_5 ∈ {2,3,4}: 3 of 4 options. Count: 2*3 = 6.
  - P_4 = 1 → 4 ∉ D. Then D = {2,3} still, and 4 ∉ D regardless of P_5. Count 0.
Case P_3 = 1 (D = {2}):
  - P_4 = 2 → 4 ∈ D, D = {2,4}. 5 ∈ D iff P_5 ∈ {2,4}: 2 of 4. Count 2.
  - P_4 = 3 → 3 ∉ D (since 3's parent is 1, subtree of 2 doesn't include 3) → 4 ∉ D. 0.
  - P_4 = 1 → 0.
Total = 6 + 2 = 8. 8/24 = 1/3 ✓.

The formula holds.

Now, one more consideration: For i < u, we need P(u ∈ D_i) = 1/i and P(both u,v ∈ D_i) = 2/(i(i+1)). ✓.

So the final formula:

Let M = (N-1)! mod p.

Answer(u,v) = M * [ A_v + A_u*(u-1)*inv[u] + (S1[v-1] - S1[u]) + S2[u-1] ] mod p

where S1[k] = sum_{i=2}^{k} A_i * inv[i], S2[k] = sum_{i=2}^{k} A_i * 2*(i-1) * inv[i] * inv[i+1], with S1[k] = 0 for k < 2, etc. Note A_u where u = 1 → A_1 = 0 (vertex 1 has no edge; and (u-1)/u = 0 anyway).

Hmm wait, but careful: when u = 1, the term A_u * (u-1)/u = 0, and S2[0] = 0, and S1[v-1] - S1[1] = sum_{i=2}^{v-1} A_i/i ✓. Good.

Also careful: what if v = u+1? Then S1[v-1]-S1[u] = S1[u] - S1[u] = 0 ✓ (empty range). Good.

Let me double check with sample 3 to be safe. N=9, A_2..A_9 = [765689282, 93267307, 563699854, 951829154, 801512848, 389123318, 924504746, 596035433]. M = 8! = 40320.

Query 1: (3,8) → expected 55973424.

Compute: Answer = M * [A_8 + A_3*(2)/3 + (S1[7] - S1[3]) + S2[2]] mod p.

S1[7] - S1[3] = sum_{i=4}^{7} A_i * inv[i] = A_4/4 + A_5/5 + A_6/6 + A_7/7.
S2[2] = A_2 * 2*1 * inv[2]*inv[3] = A_2 * 2/(6) = A_2/3.

So total inside = A_8 + (2/3)A_3 + A_4/4 + A_5/5 + A_6/6 + A_7/7 + A_2/3.

All modular arithmetic with A values as given (they're ≤ 1e9 < p? p = 998244353 ≈ 9.98e8, and A values like 951829154 < 998244353 ✓, 93267307 ✓, all A_i ≤ 1e9 but 1e9 > 998244353 — so some A might exceed p; need mod. 951829154 < 998244353 fine. Anyway we take mod.)

This is a heavy computation to do by hand. I'll trust the derivation given the verified small cases.

Actually hold on. Let me reconsider the case analysis once more for i ≤ u. We assumed P(u ∈ D_i) = 1/i where D_i is descendant set of i (with u > i, so u ∈ D_i means u is a strict descendant of i). ✓.

And P(v ∈ D_i) = 1/i ✓ (v > i).

And P(both) = 2/(i(i+1)) ✓.

C_i = (#{u ∈ D_i} - #{both}) + (#{v ∈ D_i} - #{both}) = M[1/i - 2/(i(i+1))] * 2 = 2M[1/i - 2/(i(i+1))] = 2M[(i+1) - 2]/(i(i+1)) = 2M(i-1)/(i(i+1)) ✓ same as before.

Good.

Now implementation:

Read N, Q. Read A_2..A_N (list of N-1 values). Precompute inv[1..N+1] and prefix sums S1, S2 as arrays of size N+1 (index 0..N). Then for each query compute.

To be efficient in Python: N, Q up to 2e5. Use sys.stdin.buffer.read().split().

Precompute inverses: inv = [0]*(N+2); inv[1] = 1; for i in 2..N+1: inv[i] = -(p//i)*inv[p%i] % p.

Prefix arrays: S1[i] for i in 0..N: S1[0]=S1[1]=0; for i≥2: S1[i] = (S1[i-1] + A_i * inv[i]) % p.
S2[i]: S2[0]=S2[1]=0; for i≥2: S2[i] = (S2[i-1] + A_i * 2 * (i-1) % p * inv[i] % p * inv[i+1]) % p. Note for i = N, we need inv[N+1] — precompute up to N+1.

Then per query: 
ans = M * (A[v] + A[u]*(u-1) % p * inv[u] + (S1[v-1] - S1[u]) + S2[u-1]) % p

where A[1] = 0.

Note S1[v-1] when v ≥ 2 → index v-1 ≥ 1 fine. S2[u-1] with u ≥ 1 → index ≥ 0 fine.

Let's write the code with fast I/O:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    idx = 0
    N = int(data[idx]); idx+=1
    Q = int(data[idx]); idx+=1
    A = [0]*(N+1)  # A[1]=0, A[i] for i in 2..N
    for i in range(2, N+1):
        A[i] = int(data[idx]) % MOD
        idx += 1
    # inverses up to N+1
    M = N+2
    inv = [0]*M
    inv[1] = 1
    for i in range(2, M):
        inv[i] = (-(MOD//i) * inv[MOD % i]) % MOD
    # prefix sums
    S1 = [0]*(N+1)
    S2 = [0]*(N+1)
    for i in range(2, N+1):
        S1[i] = (S1[i-1] + A[i]*inv[i]) % MOD
        S2[i] = (S2[i-1] + A[i]*2*(i-1) % MOD * inv[i] % MOD * inv[i+1]) % MOD
    fact = 1
    for i in range(1, N):
        fact = fact * i % MOD
    Mval = fact  # (N-1)!
    out = []
    for _ in range(Q):
        u = int(data[idx]); idx+=1
        v = int(data[idx]); idx+=1
        inner = (A[v] + A[u]*(u-1) % MOD * inv[u] + (S1[v-1] - S1[u]) + S2[u-1]) % MOD
        out.append(Mval * inner % MOD)
    sys.stdout.write('\n'.join(map(str, out)))
```

Wait: careful with operator precedence: `A[v] + A[u]*(u-1) % MOD * inv[u] + ...` — in Python, `A[u]*(u-1) % MOD * inv[u]` evaluates as ((A[u]*(u-1)) % MOD) * inv[u], which can be big but fine (Python handles big ints). Then the whole sum mod MOD. But A[v] up to ~1e9 and the third term up to MOD^2 ~ 1e18 — fine for Python ints. Let's write it more carefully anyway.

Note when u = 1: A[1] = 0 and inv[1] = 1, so term = 0 ✓. Also (u-1) = 0.

Edge: N=2: M size = 4, inv up to 3. S1 has size 3 (indices 0..2). Query (1,2): S1[v-1] = S1[1] = 0, S1[u]=S1[1]=0 → 0; S2[u-1]=S2[0]=0; A[v]=A[2]; A[u]=A[1]=0. Answer = 1! * A[2] = A[2] ✓.

Now let me verify sample 3 by careful modular arithmetic... that's tough but let me try to at least partially verify. Actually, maybe I can verify the logic differently: let me re-derive using an alternative brute force reasoning on a small case, e.g., N=4, and check a query with i<u.

N=4, M = 3! = 6. Let A_2=a, A_3=b, A_4=c. Enumerate all P: (P_2, P_3, P_4) with P_2 ∈{1}, P_3∈{1,2}, P_4∈{1,2,3}: 6 combos.

Let's compute the tree for each and check query (u,v) = (3,4)? Hmm, for i<u we need i ≤ 2 with u ≥ 3. Let's take query (3,4).

Formula: Answer = M[A_4 + A_3*(2/3) + (S1[3]-S1[3]) + S2[2]] = 6[c + b*2/3 + 0 + a*2*1*inv2*inv3] = 6[c + 2b/3 + a/3] = 6c + 4b + 2a.

Let's brute force. Enumerate:
1. P = (1,1,1): tree: 2→1, 3→1, 4→1. Star. dist(3,4) = b + c.
2. P = (1,1,2): 2→1, 3→1, 4→2. Path 3-1-2-4: edges 3(=A_3=b), 2(A_2=a), 4(A_4=c) → b+a+c.
3. P = (1,1,3): 4→3. Path 3-4: c.
4. P = (1,2,1): 3→2, 4→1. Path 3-2-1-4: b + a + c.
5. P = (1,2,2): 3→2, 4→2. Path 3-2-4: b + c.
6. P = (1,2,3): 3→2, 4→3. Path 3-4: c.
Sum = (b+c) + (b+a+c) + c + (b+a+c) + (b+c) + c = let's count: b appears in 1,2,4,5 → 4b. a appears in 2,4 → 2a. c appears in all 6 → 6c. Total = 4b + 2a + 6c ✓ matches formula!

Let's check another query: (2,4) with N=4. Formula: u=2, v=4: M[A_4 + A_2*(1/2) + (S1[3] - S1[2]) + S2[1]] = 6[c + a/2 + A_3/3 + 0] = 6c + 3a + 2b.

Brute force: 
1. (1,1,1): star: dist(2,4) = a + c.
2. (1,1,2): 4→2: dist = c.
3. (1,1,3): 4→3, 3→1: dist(2,4) = a + b + c.
4. (1,2,1): 3→2, 4→1: dist(2,4) = a + c.
5. (1,2,2): 3→2, 4→2: dist = c.
6. (1,2,3): 3→2, 4→3: dist(2,4) = a + b + c.
Sum: a: cases 1,3,4,6 → 4a. b: cases 3,6 → 2b. c: all → 6c. Total = 4a + 2b + 6c. But formula gave 6c + 3a + 2b. Mismatch!

Let me recheck. Formula: M[A_v + A_u*(u-1)/u + (S1[v-1]-S1[u]) + S2[u-1]].
u=2, v=4: A_v = A_4 = c ✓ (i=v case). A_u*(u-1)/u = a * 1/2 (i=u case). S1[3] - S1[2] = A_3/3 = b/3 (i=3, in range u<i<v ✓). S2[u-1] = S2[1] = 0.
So total inside = c + a/2 + b/3, times M=6: 6c + 3a + 2b. But brute force says 4a + 2b + 6c.

So the i=u case is wrong? Let's recheck: i = u = 2. C_2 = #{P: exactly one of {2,4} ∈ subtree(2)}. subtree(2) always contains 2. So exactly one ⟺ 4 ∉ subtree(2). 4 ∈ subtree(2) means 4 is a descendant of 2. Let's count from the enumeration: 
1. (1,1,1): 4→1: 4 ∉ sub(2) ✓ counts.
2. (1,1,2): 4→2: 4 ∈ sub(2) → doesn't count.
3. (1,1,3): 4→3, 3→1: 4 ∉ sub(2) ✓ counts.
4. (1,2,1): 4→1 ✓ counts.
5. (1,2,2): 4→2 ✗.
6. (1,2,3): 4→3, 3→2: 4 ∈ sub(2) ✗.
So C_2 = 3. Formula: M(1 - 1/u) = 6(1 - 1/2) = 3 ✓.

Then contribution = a * 3 = 3a. But brute force says a appears 4 times. Hmm. Let's recount the brute force: dist(2,4):
1. (1,1,1): star: 2-1, 3-1, 4-1. dist(2,4) = A_2 + A_4 = a + c ✓ (uses edge 2).
2. (1,1,2): 2→1, 3→1, 4→2. dist(2,4) = edge 4 = c ✓.
3. (1,1,3): 2→1, 3→1, 4→3. dist(2,4) = a + b + c ✓ (uses edge 2).
4. (1,2,1): 2→1, 3→2, 4→1. dist(2,4) = a + c ✓ (uses edge 2).
5. (1,2,2): 4→2. dist = c.
6. (1,2,3): 4→3, 3→2. dist(2,4) = a + b + c ✓.
So a count: cases 1,3,4,6 = 4. But C_2 = 3?? Contradiction. In case 6: 4→3, 3→2 → subtree(2) = {2,3,4}, so 4 ∈ subtree(2), so by criterion edge 2 not on path. But the path from 2 to 4 is 2-3-4 which uses edges 3 and 4, not edge 2! Indeed: 2's parent is 1 (edge 2 = between 2 and 1). Path from 2 to 4: 2 → 3 (edge 3) → 4 (edge 4). So edge 2 is NOT used. I made an error in the brute force listing for case 6!

Let me redo case 6: P = (1,2,3): P_2=1, P_3=2, P_4=3. Tree: 1-2 (edge2), 2-3 (edge3), 3-4 (edge4). dist(2,4) = A_3 + A_4 = b + c. Not a+b+c. Right!

So redo the sums for query (2,4):
1. (1,1,1): a + c
2. (1,1,2): c
3. (1,1,3): 2→1, 3→1, 4→3: dist(2,4) = A_2 + A_3 + A_4 = a+b+c
4. (1,2,1): 2→1, 3→2, 4→1: dist(2,4) = a + c
5. (1,2,2): c
6. (1,2,3): b + c
Sum: a: cases 1,3,4 → 3a ✓. b: cases 3, 6 → 2b ✓. c: 6c ✓. Total = 3a + 2b + 6c ✓ matches formula!

Let me also recheck query (3,4) brute force with corrections:
1. (1,1,1): 3→1, 4→1: dist(3,4) = b + c ✓
2. (1,1,2): 3→1, 4→2: dist = b + a + c ✓
3. (1,1,3): 4→3: dist = c ✓
4. (1,2,1): 3→2, 4→1: dist(3,4) = b + a + c ✓
5. (1,2,2): 3→2, 4→2: dist(3,4) = b + c ✓
6. (1,2,3): 3→2, 4→3: dist = c ✓
Total: 4b + 2a + 6c ✓ matches.

Let me also verify a query with u=3, v=4 and i<u where the S2 term matters — yes, S2[2] = a*2*1*inv2*inv3 = a/3, times M=6 → 2a ✓ matches.

Now let's verify a case with i in (u,v) and also larger. Let's check query (2,3), N=4: formula: M[A_3 + A_2*(1/2) + (S1[2]-S1[2]) + S2[1]] = 6[b + a/2] = 6b + 3a.
Brute force:
1. (1,1,1): 2→1, 3→1: dist = a + b
2. (1,1,2): 2→1,3→1,4→2: dist(2,3) = a + b
3. (1,1,3): 2→1,3→1,4→3: dist(2,3) = a+b
4. (1,2,1): 2→1, 3→2, 4→1: dist(2,3) = b
5. (1,2,2): 3→2: dist = b
6. (1,2,3): 3→2: dist = b
Total: a: 3 cases → 3a ✓; b: 6 → 6b ✓. 

Now the C_i for i=u=2: 3 (as computed) ✓, and i=3=v: C_3 = M = 6 ✓ (b count = 6 ✓). 

Now let's also verify sample 3's first query numerically to be safe. Let me attempt the modular computation. p = 998244353.

N=9, M = 8! = 40320.
A: A_2=765689282, A_3=93267307, A_4=563699854, A_5=951829154, A_6=801512848, A_7=389123318, A_8=924504746, A_9=596035433.

Query (3,8): expected 55973424.
Inner = A_8 + A_3 * 2 * inv3 + (A_4*inv4 + A_5*inv5 + A_6*inv6 + A_7*inv7) + A_2*2*1*inv2*inv3.

Note A_3 * 2/3 + A_2 * 2/(2*3) = 2A_3/3 + A_2/3.

Let me compute modulo p. I'll need inverses of 3,4,5,6,7 mod p.

inv2 = (p+1)/2 = 499122177.
inv3: 3 * x ≡ 1 mod p. p = 998244353. p mod 3: 9+9+8+2+4+4+3+5+3 = 47 → 47 mod 3 = 2, so p ≡ 2 mod 3. p = 3k+2. x = (2p+1)/3 = (1996488706+1)/3 = 1996488707/3 = 665496235.67 — not integer. Let's find x with 3x ≡ 1 mod p: x = (kp+1)/3 for k such that kp+1 ≡ 0 mod 3. p ≡ 2 mod 3 → 2k + 1 ≡ 0 mod 3 → 2k ≡ 2 mod 3 → k ≡ 1 mod 3. k=1: (998244353+1)/3 = 998244354/3 = 332748118. So inv3 = 332748118. Check: 3*332748118 = 998244354 = p+1 ✓.

inv4 = inv2^2 mod p, or (4x ≡ 1): x = (kp+1)/4, p ≡ 1 mod 4 (since 998244353 = 119*2^23+1, divisible by 4 → p ≡ 1 mod 4). k=1: (998244354)/4 not integer (998244354/2 = 499122177, odd). k=3: (3*998244353+1)/4 = (2994733059+1)/4 = 2994733060/4 = 748683265. So inv4 = 748683265. Check 4*748683265 = 2994733060 = 3p + 1 = 2994733059+1 ✓.

inv5: p mod 5: 998244353 mod 5 → last digit 3 → 3 mod 5. Need (kp+1) ≡ 0 mod 5 → 3k+1 ≡ 0 mod 5 → 3k ≡ 4 mod 5 → k ≡ 3 mod 5 (3*3=9≡4). k=3: (2994733059+1)/5 = 2994733060/5 = 598946612. inv5 = 598946612. Check: 5*598946612 = 2994733060 ✓ = 3p+1 ✓.

inv6 = inv2 * inv3 mod p = 499122177 * 332748118 mod p. Alternatively, x with 6x ≡ 1: (kp+1) ≡ 0 mod 6: p ≡ 2 mod 3 and p ≡ 1 mod 2 → p+1 ≡ 0 mod 3, but p+1 even? p is odd, p+1 even ✓ so p+1 ≡ 0 mod 2 and mod 3 → p+1 ≡ 0 mod 6 ✓. k=1: 998244354/6 = 166374059. inv6 = 166374059. Check 6*166374059 = 998244354 ✓.

inv7: p mod 7: 998244353 / 7: 7*142606336 = 998244352, so p ≡ 1 mod 7. Then (kp+1) ≡ 0 mod 7 → k + 1 ≡ 0 mod 7 → k = 6: (6*998244353 + 1)/7 = (5989466118+1)/7 = 5989466119/7 = 855638017. Check: 7 * 855638017 = 5989466119 ✓. inv7 = 855638017.

Now compute each term mod p:

T1 = A_8 = 924504746.

T2 = 2*A_3*inv3 = 2*93267307 * 332748118 mod p. Equivalently, 2*A_3/3 mod p. Let's compute A_3 * inv3 first: 93267307 * 332748118 mod p. Hmm, big multiplication. Let's do it step by step.

Actually, maybe an easier approach: compute the inner sum as a rational and reduce... it's still modular. Let me just carefully compute.

Let me denote p = 998244353.

Compute A_3 * inv3 mod p where A_3 = 93267307, inv3 = 332748118.
93267307 * 332748118 = ?

93267307 * 332748118 = 93267307 * (3.32748118e8). Let's compute precisely:
93267307 * 332748118 = 93267307 * 300000000 + 93267307 * 32748118.
93267307 * 3e8 = 27,980,192,100,000,000 (since 93267307*3 = 279,801,921, times 1e8 = 27,980,192,100,000,000).
93267307 * 32,748,118 = ?
  93267307 * 32,000,000 = 2,984,553,824,000,000 (93267307*32 = 2,984,553,824; ×1e6).
  93267307 * 748,118 = ?
     93267307 * 700,000 = 65,287,114,900,000
     93267307 * 48,000 = 4,476,830,736,000
     93267307 * 118 = 11,005,542,226
     Sum: 65,287,114,900,000 + 4,476,830,736,000 = 69,763,945,636,000; + 11,005,542,226 = 69,774,951,178,226.
  So 93267307 * 32,748,118 = 2,984,553,824,000,000 + 69,774,951,178,226 = 3,054,328,775,178,226.
Total: 27,980,192,100,000,000 + 3,054,328,775,178,226 = 31,034,520,875,178,226.

Now mod p: 31,034,520,875,178,226 mod 998244353.

Divide: 998244353 * 31,089,000 ≈ 3.1034e16. Let's compute 998244353 * 31,000,000 = 30,945,574,943,000,000. Subtract: 31,034,520,875,178,226 - 30,945,574,943,000,000 = 88,945,932,178,226.
Now 998244353 * 89,000 = 88,843,747,417,000. Subtract: 88,945,932,178,226 - 88,843,747,417,000 = 102,184,761,226.
998244353 * 100 = 99,824,435,300. Subtract: 102,184,761,226 - 99,824,435,300 = 2,360,325,926.
998244353 * 2 = 1,996,488,706. Subtract: 2,360,325,926 - 1,996,488,706 = 363,837,220.
So A_3 * inv3 ≡ 363,837,220. Then T2 = 2 * 363,837,220 = 727,674,440 (mod p, < p ✓).

Hmm, this is getting long but let's continue... Actually, this is a lot of work for verification. Since the derivation has been verified on multiple small cases (N=4 with several queries), I'm fairly confident. But the sample 3 check would be a good validation of the whole thing including the "i<u" formula and range handling. The formula was verified for (3,4) at N=4 which involves the S2 term. Let me instead do one more brute-force verification at a slightly larger scale where i<u spans multiple terms, e.g., N=5, query (3,5), checking symbolically. Actually the i<u formula only needs P(both) = 2/(i(i+1)) which was verified. And ranges were verified. I think it's fine.

Hmm, but let me double check the case where u=1 and also i=u=1 doesn't exist. For u=1: the term A_u*(u-1)/u = 0 ✓ and S2[0] = 0 ✓, S1[v-1]-S1[1] = sum_{i=2}^{v-1} A_i/i ✓, A_v ✓.

But wait: for u = 1, the case i=1 would be "i ≤ u" and formula for i<u is not applicable; i=u=1 gives C_1 = M(1 - 1/1) = 0 ✓ which is consistent (no edge 1 anyway). Good.

Another check: is it possible that u = v? No, u < v guaranteed.

Now let me also double check the case i = v when v = 2 (i.e., u=1, v=2): C_2 = M ✓.

Implementation details for performance: N, Q ≤ 2e5. Reading input and doing the loop in Python should be OK. Let's optimize the per-query loop a bit: precompute lists and use local variable references.

We can also vectorize the output using a loop with minimal overhead. 2e5 queries in pure Python is fine.

Let me write the final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    pos = 0
    N = int(data[pos]); pos += 1
    Q = int(data[pos]); pos += 1
    
    # A[1..N], A[1] = 0
    A = [0]*(N+2)
    for i in range(2, N+1):
        A[i] = int(data[pos]) % MOD
        pos += 1
    
    LIM = N+2
    inv = [0]*LIM
    if LIM > 1:
        inv[1] = 1
    for i in range(2, LIM):
        inv[i] = (MOD - (MOD//i) * inv[MOD % i] % MOD) % MOD
    
    S1 = [0]*(N+1)
    S2 = [0]*(N+1)
    for i in range(2, N+1):
        a = A[i]
        S1[i] = (S1[i-1] + a * inv[i]) % MOD
        S2[i] = (S2[i-1] + a * 2 * (i-1) % MOD * inv[i] % MOD * inv[i+1]) % MOD
    
    Mval = 1
    for i in range(2, N):
        Mval = Mval * i % MOD
    # (N-1)! : product 1..N-1
    
    out = []
    ap = out.append
    for _ in range(Q):
        u = int(data[pos]); pos += 1
        v = int(data[pos]); pos += 1
        inner = (A[v] + A[u] * (u-1) % MOD * inv[u] + S1[v-1] - S1[u] + S2[u-1]) % MOD
        ap(Mval * inner % MOD)
    sys.stdout.write('\n'.join(map(str, out)))

main()
```

Careful with Mval: (N-1)! = 1*2*...*(N-1). The loop `for i in range(2, N): Mval *= i` gives product 2*3*...*(N-1) = (N-1)! ✓ (for N=2: range(2,2) empty → Mval=1 = 1! ✓).

Note: inv index: for i = N in S2, we need inv[N+1], and LIM = N+2 so indices up to N+1 ✓.

Also `inv[u]` for u ≥ 1 ✓.

Now let me double check the modular inverse computation: inv[i] = -(MOD//i) * inv[MOD % i] % MOD. Standard. With the (MOD - ...) form: inv[i] = (MOD - (MOD//i)*inv[MOD%i] % MOD) % MOD ✓.

MOD % i < i always ✓ so inv[MOD % i] already computed (for i ≥ 2, MOD % i ≤ i-1 < i, and MOD % i ≥ 1 since MOD is prime and i ≤ N+1 < MOD). ✓

Now, let me reconsider performance: building inv array with a loop of 2e5 — fine. Prefix sums loop 2e5 — fine. Query loop 2e5 with a few multiplications — fine.

One more consideration on correctness: The problem says 1 ≤ P_i ≤ i-1 for 2 ≤ i ≤ N, so all (N-1)! sequences. ✓.

Hmm, let me reconsider whether the "exactly one of u,v in subtree(i)" characterization handles the case i where u,v could both be > i but... we did that.

Let me now also verify sample 3's first query with the code logic mentally... it's a lot of arithmetic. Let me try an alternative: I'll do a partial sanity check by computing the answer as a rational expression and see if plugging numbers gives 55973424. The full computation requires ~6 modular multiplications with 9-digit numbers. Let's do it — it's worth verifying.

Inner = A_8 + A_3*2*inv3 + A_4*inv4 + A_5*inv5 + A_6*inv6 + A_7*inv7 + A_2*2*1*inv2*inv3, all mod p, then times 40320.

Let me reorganize: Inner = A_8 + (2*A_3 + A_2)*inv3 + A_4*inv4 + A_5*inv5 + A_6*inv6 + A_7*inv7.

Wait: A_3 * 2 * inv3 = 2*A_3*inv3, and A_2*2*1*inv2*inv3 = A_2 * 2 * inv2 * inv3 = A_2 * inv3 (since 2*inv2 = 1). Oh nice! So A_2*2*inv2*inv3 = A_2*inv3.

So Inner = A_8 + (2*A_3 + A_2)*inv3 + A_4*inv4 + A_5*inv5 + A_6*inv6 + A_7*inv7.

Let's compute each:
A_2 = 765689282, A_3 = 93267307. 2*A_3 + A_2 = 186534614 + 765689282 = 952223896. Mod p: 952223896 - 998244353 < 0, so it's already less than p ✓ (952,223,896 < 998,244,353 ✓).

Term X = 952223896 * inv3 mod p = 952223896 * 332748118 mod p.

Alternative: X = (2A_3 + A_2)/3 mod p. Hmm, we can compute as: find y such that 3y ≡ 952223896 mod p. If 952223896 ≡ 0 mod... we need y = (952223896 + k*p)/3 for some k making it divisible by 3. 952223896 mod 3: digit sum: 9+5+2+2+2+3+8+9+6 = 46 → 46 mod 3 = 1. p mod 3 = 2. We need 952223896 + k*p ≡ 0 mod 3 → 1 + 2k ≡ 0 mod 3 → 2k ≡ 2 mod 3 → k ≡ 1 mod 3. k=1: (952223896 + 998244353)/3 = 1950468249/3 = 650156083. So X = 650156083. Check: 3 * 650156083 = 1950468249 = 952223896 + 998244353 ✓. 

So X = 650156083.

Term Y4 = A_4 * inv4 = 563699854 / 4 mod p: need y with 4y ≡ 563699854 mod p. 563699854 is even: 563699854/2 = 281849927 (odd). So (563699854 + k*p) ≡ 0 mod 4: 563699854 mod 4 = 563699854 - 563699852 = 2 (since 563699852 divisible by 4? 563699852/4 = 140924963 ✓ so yes, 563699854 ≡ 2 mod 4). p ≡ 1 mod 4. Need 2 + k ≡ 0 mod 4 → k ≡ 2 mod 4. k=2: (563699854 + 2*998244353)/4 = (563699854 + 1996488706)/4 = 2560188560/4 = 640047140. So Y4 = 640047140. Check: 4*640047140 = 2560188560 = 563699854 + 1996488706 ✓.

Term Y5 = A_5 * inv5 = 951829154/5 mod p: need y with 5y ≡ 951829154 mod p. 951829154 mod 5 = 4. p ≡ 3 mod 5. Need 4 + 3k ≡ 0 mod 5 → 3k ≡ 1 mod 5 → k ≡ 2 mod 5 (3*2=6≡1). k=2: (951829154 + 1996488706)/5 = 2948317860/5 = 589663572. So Y5 = 589663572. Check: 5*589663572 = 2948317860 ✓ = 951829154 + 1996488706 ✓.

Term Y6 = A_6 * inv6 = 801512848/6 mod p: need y with 6y ≡ 801512848 mod p. 801512848 mod 6: it's even; mod 3: digit sum 8+0+1+5+1+2+8+4+8 = 37 → 1 mod 3. So 801512848 ≡ 4 mod 6 (even and ≡1 mod 3 → numbers ≡ 4 mod 6: 4 mod 3 = 1 ✓ and even ✓). p ≡ 998244353 mod 6: p odd, p mod 3 = 2 → p ≡ 5 mod 6. Need 4 + 5k ≡ 0 mod 6 → 5k ≡ 2 mod 6 → k ≡ 4 mod 6 (5*4=20 ≡ 2 mod 6 ✓). k=4: (801512848 + 4*998244353)/6 = (801512848 + 3992977412)/6 = 4794490260/6 = 799081710. So Y6 = 799081710. Check: 6*799081710 = 4794490260 ✓.

Term Y7 = A_7 * inv7 = 389123318/7 mod p: need y with 7y ≡ 389123318 mod p. 389123318 mod 7: Let's compute. 7*55589045 = 389123315, so 389123318 ≡ 3 mod 7. p ≡ 1 mod 7. Need 3 + k ≡ 0 mod 7 → k ≡ 4 mod 7. k=4: (389123318 + 4*998244353)/7 = (389123318 + 3992977412)/7 = 4382100730/7 = 626014390. Check: 7*626014390 = 4382100730 ✓. So Y7 = 626014390.

Now Inner = A_8 + X + Y4 + Y5 + Y6 + Y7 mod p
= 924504746 + 650156083 + 640047140 + 589663572 + 799081710 + 626014390.

Sum step by step:
924504746 + 650156083 = 1,574,660,829. Mod p: 1,574,660,829 - 998,244,353 = 576,416,476.
+ 640,047,140 = 1,216,463,616 → -998,244,353 = 218,219,263.
+ 589,663,572 = 807,882,835 (< p) → 807,882,835.
+ 799,081,710 = 1,606,964,545 → -998,244,353 = 608,720,192.
+ 626,014,390 = 1,234,734,582 → -998,244,353 = 236,490,229.

So Inner = 236,490,229. Then Answer = 40320 * 236,490,229 mod p.

Compute 40320 * 236,490,229 = 236,490,229 * 40,000 + 236,490,229 * 320.
236,490,229 * 40,000 = 9,459,609,160,000.
236,490,229 * 320 = 75,676,873,280.
Total = 9,535,286,033,280.

Now mod 998,244,353: 998,244,353 * 9,000 = 8,984,199,177,000. Subtract: 9,535,286,033,280 - 8,984,199,177,000 = 551,086,856,280.
998,244,353 * 500 = 499,122,176,500. Subtract: 551,086,856,280 - 499,122,176,500 = 51,964,679,780.
998,244,353 * 52 = 51,908,706,356. Subtract: 51,964,679,780 - 51,908,706,356 = 55,973,424.

Total quotient was 9000+500+52 = 9552, remainder = 55,973,424. 

Expected output for query (3,8): 55973424 ✓✓✓ 

So the formula is confirmed with sample 3's first query.

Now let's finalize the code. Let me also consider potential performance improvements: reading 2e5+... tokens; using `map(int, data)`. Perhaps convert all to int at once with `data = sys.stdin.buffer.read().split()` and then `ints = list(map(int, data))`. That's fine.

For speed, I'll precompute the answers via a loop. Let's write clean code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    N = int(data[0]); Q = int(data[1])
    A = [0]*(N+2)
    for i in range(2, N+1):
        A[i] = int(data[i]) % MOD   # data[2 + (i-2)] = data[i]
    ...
```

Indeed A_i (for i from 2 to N) is at index i in data (since data[0]=N, data[1]=Q, data[2]=A_2, ...). Nice.

Then queries start at index N+1: query j (0-based) has u at data[N+1+2j], v at data[N+2+2j].

Code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    N = int(data[0]); Q = int(data[1])
    A = [0]*(N+2)
    for i in range(2, N+1):
        A[i] = int(data[i]) % MOD
    LIM = N + 2
    inv = [0]*(LIM)
    inv[1] = 1
    for i in range(2, LIM):
        inv[i] = (MOD - (MOD//i) * inv[MOD % i] % MOD) % MOD
    S1 = [0]*(N+1)
    S2 = [0]*(N+1)
    for i in range(2, N+1):
        a = A[i]
        S1[i] = (S1[i-1] + a * inv[i]) % MOD
        S2[i] = (S2[i-1] + a * 2 * (i-1) % MOD * inv[i] % MOD * inv[i+1]) % MOD
    Mv = 1
    for i in range(2, N):
        Mv = Mv * i % MOD
    out = []
    base = N + 1
    for j in range(Q):
        u = int(data[base + 2*j]); v = int(data[base + 2*j + 1])
        inner = (A[v] + A[u]*(u-1) % MOD * inv[u] + S1[v-1] - S1[u] + S2[u-1]) % MOD
        out.append(Mv * inner % MOD)
    sys.stdout.write('\n'.join(map(str, out)))

main()
```

Hmm, careful: `A[u]*(u-1) % MOD * inv[u]` — with A[u] < MOD and (u-1) ≤ 2e5, product < 2e14, then % MOD, then * inv[u] < 1e9 → < 1e18 fine.

Also for LIM = N+2 with N ≥ 2 → LIM ≥ 4, inv[1] assignment fine.

Edge case N=2: A has size 4; loop i in 2..2. inv up to index 3. S1, S2 size 3. Query (1,2): u=1,v=2: A[2] + A[1]*0*inv[1] + S1[1] - S1[1] + S2[0] = A[2]. Mv: range(2,2) empty → 1. Answer = A[2] ✓.

Potential issue: what if the input has fewer tokens? Assume well-formed.

For speed, maybe use `int` conversion via a precomputed list: `vals = list(map(int, data))` — 4e5+ conversions, fine.

Let me finalize with that for clarity/speed.

Also, output with '\n'.join.

One more thought: the problem might have u_i > v_i? Constraint says 1 ≤ u_i < v_i ≤ N. But to be safe, I could swap if u > v. Let's add a swap for safety: if u > v: swap. That's cheap. Actually the formula assumes u < v; adding a swap is safe. Let me include it.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    N = int(data[0]); Q = int(data[1])
    vals = data
    A = [0]*(N+2)
    for i in range(2, N+1):
        A[i] = int(vals[i]) % MOD
    LIM = N + 2
    inv = [0]*LIM
    inv[1] = 1
    for i in range(2, LIM):
        inv[i] = (MOD - (MOD//i) * inv[MOD % i] % MOD) % MOD
    S1 = [0]*(N+1)
    S2 = [0]*(N+1)
    for i in range(2, N+1):
        a = A[i]
        S1[i] = (S1[i-1] + a * inv[i]) % MOD
        S2[i] = (S2[i-1] + a * 2 * (i-1) % MOD * inv[i] % MOD * inv[i+1]) % MOD
    Mv = 1
    for i in range(2, N):
        Mv = Mv * i % MOD
    base = N + 1
    out = []
    ap = out.append
    for j in range(Q):
        u = int(vals[base + 2*j]); v = int(vals[base + 2*j + 1])
        if u > v:
            u, v = v, u
        inner = (A[v] + A[u]*(u-1) % MOD * inv[u] + S1[v-1] - S1[u] + S2[u-1]) % MOD
        ap(Mv * inner % MOD)
    sys.stdout.write('\n'.join(map(str, out)))

main()
```

Wait, there's a subtlety: A array indexing for i in range(2, N+1) uses data[i] — but data[0] and data[1] are N and Q, data[2] = A_2. Yes, data[i] = A_i for i in [2, N] ✓.

I think we're done. Let me also double check the formula derivation once more for the case u < i < v including i = v boundary — done.

One more: for i < u, the formula 2M(i-1)/(i(i+1)) — at i = 2 gives 2M/6 = M/3; verified with N=5 example earlier (C_2 = 8 = 24/3 ✓).

Let me finally double-check the derivation for the general "i<u" case with a brute force at N=5, query (4,5) — involves S2[3] = A_2*2*1*inv2*inv3 + A_3*2*2*inv3*inv4. Formula: M[A_5 + A_4*3/4 + (S1[4]-S1[4]) + S2[3]] = M[A_5 + 3A_4/4 + A_2/3 + 4A_3/(3*4)] = M[A_5 + 0.75A_4 + A_2/3 + A_3/3]. With M = 24: 24A_5 + 18A_4 + 8A_2 + 8A_3.

Let's brute force query (4,5) at N=5: P_2 ∈ {1}, P_3 ∈ {1,2}, P_4 ∈{1,2,3}, P_5∈{1,2,3,4}: 24 combos. dist(4,5) = ?

Note dist(4,5) = A_4 + A_5 - 2*A_L where L = LCA(4,5) if L ≠ 4,5... Actually dist(4,5) = A_4 + A_5 - 2*A_w where w is the child of LCA on the path (the LCA itself's edge isn't included). Hmm, let's just do the sum differently: sum over all P of dist(4,5) = A_4 * C_4 + A_5 * C_5 + A_3 * C_3 + A_2 * C_2.

C_4 (i=u): M(1-1/4) = 24*3/4 = 18 ✓ (formula gives 18A_4).
C_5 (i=v): 24.
C_3 (u<i<v, i=3): M/3 = 8 ✓.
C_2: 2M(i-1)/(i(i+1)) = 2*24*1/6 = 8 ✓.

Let's verify C_4 = 18 by direct reasoning: edge 4 on path(4,5) iff exactly one of {4,5} ∈ subtree(4). 4 ∈ subtree(4) always; so iff 5 ∉ subtree(4). P(5 ∈ subtree(4)) = 1/4 → count = 24*3/4 = 18 ✓ (using P(5∈sub(4)) = 1/4).

C_3: 5 ∈ subtree(3) w.p. 1/3 → count 8 ✓; and 4 ∉ subtree(3) since 4 > 3? NO WAIT: 4 > 3, so 4 could be in subtree(3)! Let me recheck the case: u=4, v=5, i=3. Since i=3 < u=4, this is the "i < u" case, not the "u<i<v" case! I mislabeled. Let me redo: u=4, v=5. i ranges 2..5. i < u means i ∈ {2,3}. i = u = 4. i = v = 5.

So formula: S2[3] = sum_{i=2}^{3} A_i * 2(i-1)/(i(i+1)) → for i=2: A_2*2*1/(2*3) = A_2/3; for i=3: A_3*2*2/(3*4) = A_3*4/12 = A_3/3. Times M=24: 8A_2 + 8A_3 ✓ consistent with what I wrote.

Now verify C_2 = 8 by direct: exactly one of {4,5} ∈ subtree(2). P(4 ∈ D_2) = 1/2, P(5 ∈ D_2) = 1/2, P(both) = (1/2)(2/3) = 1/3. XOR = 1/2+1/2-2/3 = 1/3 → count 8 ✓.

And C_3 = 8: P(4 ∈ D_3) = 1/3, P(5 ∈ D_3) = 1/3, both = (1/3)(2/4) = 1/6. XOR = 1/3+1/3-2/6 = 1/3 → count 8 ✓.

Great. Let's do a partial brute-force verification of C_3 = 8 for N=5 (i.e., P(4 and 5 both in D_3) = 1/6, and P(exactly one) = 1/3). D_3: starts {3}, then 4 attaches to uniform in {1,2,3}: 4 ∈ D_3 iff P_4 = 3 (prob 1/3). Then 5 attaches to uniform in {1,2,3,4}: 
- P_4 = 3 (prob 1/3): D = {3,4}. 5 ∈ D iff P_5 ∈ {3,4}: prob 2/4 = 1/2. So both: 1/3 * 1/2 = 1/6 ✓. 5 ∉ D: 1/3*1/2 = 1/6.
- P_4 ≠ 3 (prob 2/3): 4 ∉ D_3. 5 ∈ D_3 iff P_5 ∈ D_3 = {3} (and 4's subtree... wait, D_3 = descendants of 3; if P_4 ≠ 3, then 4 ∉ D. But could 5 ∈ D_3? Only if P_5 ∈ D_3. D_3 = {3} at that point (or possibly 4 if 4 ∈ D). So 5 ∈ D_3 iff P_5 = 3: prob 1/4. So (exactly one: 5 ∈ D_3, 4 ∉ D_3): 2/3 * 1/4 = 1/6.
Total exactly one: 1/6 + 1/6 = 1/3 ✓. 

Everything checks out. Final answer code below.

Let me write it cleanly.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    N = int(data[0]); Q = int(data[1])
    A = [0]*(N+2)
    for i in range(2, N+1):
        A[i] = int(data[i]) % MOD
    LIM = N + 2
    inv = [0]*LIM
    inv[1] = 1
    for i in range(2, LIM):
        inv[i] = (MOD - (MOD // i) * inv[MOD % i] % MOD) % MOD
    S1 = [0]*(N+1)
    S2 = [0]*(N+1)
    for i in range(2, N+1):
        a = A[i]
        S1[i] = (S1[i-1] + a * inv[i]) % MOD
        S2[i] = (S2[i-1] + a * 2 * (i-1) % MOD * inv[i] % MOD * inv[i+1]) % MOD
    Mv = 1
    for i in range(2, N):
        Mv = Mv * i % MOD
    base = N + 1
    out = []
    ap = out.append
    p = 2*base  # not needed
    for j in range(Q):
        k = base + 2*j
        u = int(data[k]); v = int(data[k+1])
        if u > v:
            u, v = v, u
        inner = (A[v] + A[u]*(u-1) % MOD * inv[u] + S1[v-1] - S1[u] + S2[u-1]) % MOD
        ap(Mv * inner % MOD)
    sys.stdout.write('\n'.join(map(str, out)))

main()
```

That should be it. Maybe remove the unused p variable.

Actually, potential speed issue: int(data[k]) conversions for 4e5 tokens — fine.

Done.
</thinking>

## Analysis

For each edge $i$ (between $i$ and $P_i$), the edge lies on the path $u \leftrightarrow v$ iff **exactly one** of $u,v$ lies in $\text{subtree}(i)$.

Since the parent array is uniform over all $(N-1)!$ options, let $M=(N-1)!$ and use these facts about the random increasing tree (descendant set $D_i$ of $i$ grows as a Pólya‑urn sequence — the success pattern is exchangeable):

- $\Pr[j \in D_i] = 1/i$ for $j>i$
- $\Pr[u,v \in D_i] = \frac{1}{i}\cdot\frac{2}{i+1}$ for $i<u<v$

Counting $C_i = \#\{P : \text{edge } i \text{ separates } u,v\}$ for $u<v$:

- $i>v$: $C_i=0$
- $u<i<v$: only $v$ can be inside → $C_i = M/i$
- $i=v$: $C_v = M$
- $i=u$: $u$ is always inside, need $v\notin$ → $C_u = M\frac{u-1}{u}$
- $i<u$: $C_i = M\left(\frac1i+\frac1i-2\cdot\frac{2}{i(i+1)}\right)=\frac{2M(i-1)}{i(i+1)}$

So with prefix sums $S1[k]=\sum_{i\le k}A_i/i$ and $S2[k]=\sum_{i\le k}\frac{2(i-1)A_i}{i(i+1)}$:

$$\text{Ans}=M\Big[A_v + A_u\frac{u-1}{u} + (S1[v-1]-S1[u]) + S2[u-1]\Big]$$

Verified against sample 1, 2, and query 1 of sample 3 ($55973424$).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    MOD = 998244353
    N = int(data[0]); Q = int(data[1])

    A = [0] * (N + 2)
    for i in range(2, N + 1):
        A[i] = int(data[i]) % MOD   # data[i] is A_i

    LIM = N + 2
    inv = [0] * LIM
    inv[1] = 1
    for i in range(2, LIM):
        inv[i] = (MOD - (MOD // i) * inv[MOD % i] % MOD) % MOD

    S1 = [0] * (N + 1)   # sum A_i / i
    S2 = [0] * (N + 1)   # sum 2(i-1)A_i/(i(i+1))
    for i in range(2, N + 1):
        a = A[i]
        S1[i] = (S1[i - 1] + a * inv[i]) % MOD
        S2[i] = (S2[i - 1] + a * 2 * (i - 1) % MOD * inv[i] % MOD * inv[i + 1]) % MOD

    Mv = 1                     # (N-1)!
    for i in range(2, N):
        Mv = Mv * i % MOD

    base = N + 1
    out = []
    ap = out.append
    for j in range(Q):
        k = base + 2 * j
        u = int(data[k]); v = int(data[k + 1])
        if u > v:
            u, v = v, u
        inner = (A[v] + A[u] * (u - 1) % MOD * inv[u]
                 + S1[v - 1] - S1[u] + S2[u - 1]) % MOD
        ap(Mv * inner % MOD)

    sys.stdout.write('\n'.join(map(str, out)))

main()
```