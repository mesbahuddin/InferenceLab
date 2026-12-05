<thinking>
Classic problem: build two graphs — graph with edges u->v (forward) and graph with edges v->u (reverse). State: vertex plus orientation. Actually standard solution: BFS/Dijkstra where we consider "levels": with k reversals, the reachable set... The standard approach: do BFS in the "bidirectional" graph.

Standard solution: Build graph where nodes are (vertex, parity?) No — actually the classic trick: Since reversing edges twice returns to original, and we only need to consider... Hmm, but the state of edges is global.

The known solution for this problem (AtCoder ABC ... "Reverse and Compare"? Actually it's AGC ... let me recall). This is AtCoder problem "Directed Graph"? Let me think: This looks like ABC 194 F? Hmm.

Actually I recall this is from AtCoder "Typical contest"? Let me think about the solution.

Key observation: Consider a walk from 1 to N with reversals. Between reversals, the direction used is fixed (either original or reversed). Suppose we alternate: forward, reverse, forward, reverse, ... Actually consecutive reversals are wasteful (cost 2X with no movement, unless... reversal twice gives same graph, so no reason). But wait—reversal changes the entire graph, and the "position" within it. Let's think: sequence of moves and reversals. The direction pattern is a sequence of segments; direction alternates each reversal? No: reversal flips graph direction. If you reverse twice, you get the original. But you could reverse, move, reverse (back to original), move along original direction. So direction segments: after each reversal, direction flips. So directions alternate: F, R, F, R, ... or R, F, R,...

Hmm, but actually consecutive reversals: reverse twice = identity, so pointless (wastes 2X). So the directions alternate strictly.

So the path looks like: use forward edges for some steps, then reverse and use backward edges, etc.

But careful: reversing the edges doesn't move you; you stay at the same vertex. So the path in the graph: v0=1 -> v1 -> ... using forward edges; then reverse; then use backward edges (i.e., edges v_i -> v_{i-1} in the original direction means we can go from v_i to v_{i-1}... wait).

Let's formalize: We're at vertex v. Forward move: along edge (v -> u) in original graph. After a reversal, the graph's edges are reversed, so a "forward move" in the reversed graph is along an original edge (u -> v), i.e., in the original graph we traverse backwards.

So effectively: total path is a walk where each step either follows a forward edge or a backward edge of the original graph, and each change of direction type costs X. But note: reversing when we're at vertex v just changes the allowed direction. But important detail: reversing the graph and then reversing back — the alternation is strict, so number of direction changes counted = number of reversals. But if we go F, R, F: 2 reversals, cost 2X. Alternatively, is there any way to do it cheaper? The path in the original graph is a sequence of edges; between consecutive steps, the direction type either stays the same (no reversal) or changes (one reversal). So total cost = (#steps) + X * (#direction changes) — wait but could you reverse multiple times in a row? That's 2X+ wasted, never beneficial. Could you reverse an even number of times to keep the same direction? Yes but pointless (cost ≥ 2X extra). So minimum cost = min over walks from 1 to N of (#edges used) + X * (#times the direction type changes between consecutive edges).

Hmm wait, but there's a subtlety: after reversing, the direction alternates. But there's another subtlety: it's a directed graph; a forward step uses edge (v,u), a backward step uses edge (u,v) meaning we go from v to u via original edge u->v. So each step uses an edge, and direction type is forward or backward relative to that edge.

So we want to minimize: number of edge traversals + X * number of "switches" between forward and backward steps.

Now, this is a shortest path problem. State: (vertex, current direction type). Dijkstra over 2N states with edge weights 1 (same type) and 1+X (switch). Hmm, but wait — is that correct? Actually careful: switching direction type: if we do a forward step then a backward step, that's a reversal costing X. But is the direction determined solely by the previous step? Let's double check with sample 2: path 1->2 (forward), then 2 ... we need to reach 5. Edge 3->5 in original: going from 3 to 5 is forward. Edge 3->1 means from 1 to 3 is backward. So 1->2 forward, then from 2 we can use edges incident: 1->2 (backward: 2->1), 2->4 (forward), 5->2 (backward: 2->5). So 2->5 backward cost X=1, then 5? we need to reach N=5, so we reach it. Total steps 2 + X*1 = 3. Correct.

Sample 1: X=5. Path 1->2->4 forward, 4->3 backward (edge 4->3? original edge is 4->3 yes: "4 3" so 4->3 is forward). Hmm, edges: 1->2, 2->4, 3->1, 3->5, 4->3, 5->2. Path: 1->2 (fwd), 2->4 (fwd), 4->3 (fwd), 3->5 (fwd): 4 steps, 0 switches. Cost 4. Yes matches.

Sample 3: 8 vertices, N=8, edges: 2->1, 2->3, 4->3, 4->5, 6->5, 6->7, 8->7. Start 1, target 8. X huge. Path from 1 to 8: 1 -> 2 (backward of 2->1), 2 -> 3 (forward? edge 2->3 forward), hmm need to reach 8. 8->7, so from 7 to 8 is backward. Path: 1 -(bwd via 2->1)-> 2 -(fwd 2->3)-> 3? then 3 -> 4 backward (4->3), 4 -> 5 fwd, 5 -> 6 backward, 6->7 fwd, 7 -> 8 backward. Steps: 7 steps, switches: bwd,fwd,bwd,fwd,bwd,fwd,bwd = 6 switches. Cost = 7 + 6X = 7 + 6*613566756 = 7 + 3681400536 = 3681400543. Hmm, but answer is 4294967299. Let's compute: 4294967299 - 7 = 4294967292; /613566756 = 7.0000...? 613566756*7 = 4294967292. Yes! So 7 switches, 7 steps. Hmm so my count of steps must be different, or switches count differently.

Hmm, so 7 steps and 7 switches means path alternates starting with a switch... Let's think again. Path: 1, 2, 3, 4, 5, 6, 7, 8: 7 steps. If each consecutive pair alternates direction type, with 7 steps there are 6 adjacent pairs, so 6 switches max in my model. But answer has 7 switches. So the model is different!

Ah I see — the subtlety: after reversing, the moves available change, but also the reversal operation itself... Hmm. Let's reconsider. Maybe the alternation isn't the issue; maybe there's a scenario where you reverse and the direction of travel for a single edge... Let's reconsider: Perhaps a single "step" can be preceded by a reversal such that... no.

Wait — maybe the issue: consider a self-loop? No.

Hmm, let's reconsider: maybe the intended interpretation is different. Let's reconsider the problem: maybe going 1->2->3->4->5->6->7->8 but the edges needed: to go from 1 to 2 we need edge 2->1 reversed. Then to go 2->3, edge 2->3 forward — but after reversing the graph, edge 2->1 becomes 1->2 and edge 2->3 becomes 3->2. So we'd need to reverse back, making 2->1 -> 2->1 again (forward? no wait).

Let me carefully track: Initially edges as given. At vertex 1. To move 1->2, we need edge 1->2 which doesn't exist; we must reverse: now edges reversed: 1->2 exists (from 2->1), 3->2, 3->4, 5->4, 5->6, 7->6, 7->8. Cost X. Move 1->2 (cost 1). Now at 2, reversed graph. Move 2->3? Not present in reversed graph (we have 3->2). So reverse again: cost X, back to original graph: edges 2->1,2->3,... Now move 2->3 cost 1. Then at 3: to go to 4, need 3->4: reverse: cost X -> 4->3, ... etc.

So the sequence: reverse, move, reverse, move, ... Each step costs X + 1 for 7 steps: 7(X+1) = 7X+7 = 4294967292+7 = 4294967299. Yes! That matches.

So the correct model: the direction of travel must alternate for each edge in this case, but my count said 6 switches for 7 steps with alternation. Let me recount: Steps: step1 = 1->2 (requires graph reversed once: state R), step2 = 2->3 (requires original graph: state F). So switch before each step, including before step 1! Because we start in state F at vertex 1, and to do step 1 we need to reverse.

Ah, I see: In my model, I said cost = steps + X * (#direction changes between consecutive steps). But actually if the first step is a backward step, we need to reverse first: cost X. So the model should count: reversals = number of direction changes in the sequence (d0, d1, ..., d_{k}) where d0 is... hmm. Let's define: state before step i is s_i ∈ {F, R}, s_0 = F. Step i uses direction d_i (the direction in current state graph we traverse forward in the current graph). If we traverse the edge forward in current graph: s_{i+1} = s_i, and the edge direction relative to original is "forward" if s_i = F, "backward" if s_i = R. If we reverse before step i: s_{i+1} = flip(s_i), cost X.

So essentially: for each step, we choose an original edge and a traversal direction (fwd or bwd w.r.t. original); the number of reversals = number of indices i where the required graph state changes from F to R or R to F relative to the initial state F. Required state for traversing edge e in direction d: state must be F if d=forward; R if d=backward. So reversals needed = number of sign changes in the sequence (state_0 = F, state_1, ..., state_k) where state_i is required state before step i+1, and state_0 = F.

So total cost = k + X * (#sign changes in sequence F, s_1, s_2, ..., s_k).

In the sample: sequence F (initial), then required states: R, F, R, F, R, F, R → sign changes: 7. Yes! Because the initial F counts.

So the cost = steps + X * (number of alternations including from initial F to the first step's required state).

So the model: Dijkstra on states (vertex, s) where s ∈ {0=F, 1=R} representing current graph orientation, and start state (1, 0) with cost 0. From (v, s): either move along an edge of the current orientation graph (cost 1) to (u, s), or reverse (cost X) to (v, 1-s). Then answer = min over states of dist[(N, s)].

Number of states = 2N = 4*10^5, edges: 2*M*2 (both orientations, both states) = 4M moves plus 2N reversal edges. Dijkstra with heap in Python: ~ (2N + 4M) = 400000 + 800000 = 1.2M edges. That may be slow in Python but feasible with careful implementation using arrays and heapq.

Hmm, but actually there's a simpler observation: since weights are 1 and X, we can think: the number of reversals... Alternative approach: BFS-based with layered structure. But Dijkstra should be fine if implemented efficiently.

Actually, there's a much simpler known solution: The answer = min over k (number of reversals) of ... Hmm, but note that in an optimal path, we never do two reversals in a row and the reversal edges cost X. Actually there's a neat trick: the graph states alternate, so we can model as: dist to (v, s) — but note dist[(v,1)] = dist[(v,0)] + X if... no, not exactly.

Let's just do Dijkstra efficiently.

Efficient Dijkstra in Python: use heapq with encoded (dist, node) where node = vertex*2 + s? Or better, use arrays with adjacency in CSR format (arrays of ints) for speed.

Alternative approach avoiding Dijkstra: note that the graph structure — since each move costs 1 and reversal costs X. Consider "phases": Let's define d0[v] = BFS distance in original graph from 1, d1[v] = BFS distance in reversed graph from 1? Hmm, but after the first reversal you might... Actually think of it as: the path is: segment 0 in orientation F, then reverse, segment in orientation R, etc. Cost = total length + X * (number of reversals). But the number of reversals is determined by alternation. Hmm, but wait: is it required that the direction alternates? Not necessarily; you can have consecutive steps in the same orientation. So the number of reversals ≤ number of alternations.

Let's think of a cleaner formulation. Let f[v] = shortest distance from 1 to v in original graph, and using the reversed graph... The path: start at 1 in orientation F, walk in F for a while (cost a), reverse (X), walk in R (cost b), reverse (X), walk in F (c), ... Total = sum of walk lengths + X * (#reversals). Since walking in F from vertex u to vertex w costs dist_F(u, w) at minimum, and the path decomposes into segments at reversal points.

Hmm, so the answer = min over even/odd number of reversals. This is essentially a shortest path where the "state" is (vertex, orientation), but we could compress: define A[v] = min cost to be at v in orientation F, B[v] = min cost to be at v in orientation R. Then:
- A can be reached from: BFS-relaxation within F-orientation from any node with finite A value, plus B[v] + X (reverse at v), plus reverse relaxation.

This is like a Dijkstra with two "BFS layers". Hmm, Dijkstra with 0-1... The weights are 1 and X which can be up to 1e9, so standard Dijkstra with heap.

Alternatively: think of it as: cost = (number of reversals)*X + (path length). Since path length ≤ ... hmm, we could do: for each possible number of reversals r (0 to some bound), compute... that's complicated.

Actually, there's a neat approach: The answer equals min over r of (minDist with exactly ≤ r reversals...) Hmm.

Let me think about the structure more: define D_r[v] = min cost to reach v using at most r reversals? Then D_{r}[v] satisfies: D_0[v] = BFS in F from 1. D_r[v] = min( BFS_relax(D_{r-1}), BFS_relax_rev(D_r from... )). Hmm, careful: D_r[v] = min over: (a) BFS in F starting from the set of nodes with values D_{r-1}[u] (cost X + D_{r-1}[u]) — i.e., multi-source BFS with initial distances; (b) BFS in R from set with values D_r computed similarly (reverse then walk). Actually more precisely, we alternate: after an odd number of reversals we're in R, after even in F.

Let E_r[v] = min cost to reach v in orientation... Let's define:
- P_r[v] = min cost to be at v with r reversals used (ending orientation F if r even, R if r odd).

Then P_r[v] = min( BFS_forward_from(P_{r-1}) [v], BFS_backward_from(P_{r-2}... ) ) hmm. Let's define more carefully:

Let F_r[v] = min cost to reach v in orientation F using r reversals (so r even... no, r can be any, but orientation is determined by parity of r). Let's just define A_r[v] = min cost to reach v with r reversals used, and orientation determined by parity of r: even → F, odd → R.

A_0[v] = dist_F(1, v).
A_r[v] = min( min_u [A_{r-1}[u] + X + dist_{orientation(r)}(u, v)], min_u [A_{r-2}[u] + 2X + dist_{orientation(r)}(u,v)] ... ). Actually since using fewer reversals is captured by A_{r-1} then A_{r} which includes "0 extra reversals" (i.e., A_r[v] ≤ ... hmm, need A_r[v] = min(A_{r-1}[v], transitions from A_{r-1})).

This is getting complex; Dijkstra is simpler and general. Let's estimate performance.

N, M up to 2e5. States: 2N = 4e5. Transitions: For each state (v, s), outgoing move edges: edges incident in that orientation: total across both states = 2 * (sum of degrees) = 2 * 2M = 4M = 8e5. Plus reversal edges: 2N = 4e5. Total ~1.2e6 edge relaxations. In Python with heapq, that's maybe 2-5 seconds. Hmm, might be acceptable? Risky.

Better idea: Since the edge weights are 1 and X, we could use a different algorithm: Dijkstra where we treat it as 0-1 BFS-like? Not 0-1.

Alternative: Dial's algorithm? Distances can be huge.

Alternative approach: use the structure. Let me think about a two-phase approach:

Observation: the number of reversals in an optimal solution is at most... well, it can be up to ~path length. Hmm.

Alternative clean approach: This is essentially the problem: minimize (path length) + X * (alternations). Equivalent to: Dijkstra over 2N states but we can implement Dijkstra with a "bucket" approach based on the number of reversals: Because all edge weights are 1 or X, dist values have form (a + b*X). Hmm.

Actually here's a cleaner way: Think of the process as BFS in the 2N-state graph where each move edge has weight 1 and each reversal edge has weight X. We can do Dijkstra where we process in "rounds": Let's define the cost as pairs (k, l) meaning k moves... no, the counts don't decompose simply since both matter.

Hmm, alternative: Let me think of the well-known solution to this problem. I believe this is ABC 219 F? Or "AtCoder Grand Contest"? Let me think... "Reverse the edges, cost X, reach N from 1" — I recall this being ARC 118 or ABC 227? Hmm. Let me recall: This is problem from ABC 236 or "Typical DP"? 

I think the standard solution is: BFS on the "double graph": Consider the graph where we create two copies (even/odd reversal) and note something like: it's optimal to reverse only at vertices where... Hmm.

Alternative standard solution I recall: Because reversing twice returns to the start, and reversal cost X ≥ 1, the answer's structure: The answer equals min over vertices... hmm.

Actually, here's a thought: maybe there's a simplification: the optimal solution reverses the graph at most... no, sample 3 shows many reversals.

OK let's just implement Dijkstra efficiently. But maybe we can reduce: Note that from state (v, s), moving forward costs 1 and reversing costs X. So a path in the 2N graph alternates. Since X ≥ 1 and moving costs 1... 

Hmm, here's an important simplification: Instead of Dijkstra with arbitrary X, note that the cost from (v,0) to (v,1) via reversal is X, but you could also do: reverse at v, walk somewhere, ... The point is the "reversal" edges form a perfect matching between (v,0) and (v,1) with weight X.

Dijkstra implementation with heap: 1.2M pushes worst case. Each push/pop with heapq is ~1 microsecond-ish for small heaps but with overhead maybe 1-2 µs. Total maybe 3-6 seconds. Hmm, risky but maybe fine. Let's optimize using arrays and CSR representation, and avoid pushing too many.

Alternative optimization: use "Dijkstra with the fact that the graph is bipartite-ish"? Hmm.

Let me think of a smarter algorithm.

Idea: Let f = BFS distance from vertex 1 in the forward graph (orientation F) — dF1[v]. Let g = BFS distance from vertex N in ... hmm, we need the "reverse" direction: to reach N we want... Let's define:
- A[v] = min cost from 1 to v in F-orientation graph = BFS from 1 in graph G.
- B[v] = min cost from 1 to v in R-orientation graph = BFS from 1 in graph G^R (which equals BFS from v to 1 in G... no, BFS in reversed graph from 1 = shortest path from 1 to v in reversed graph = shortest path v->1 in G).

Hmm. Let's think of it as: the path is a sequence of vertices 1 = v0, v1, ..., vk = N, with each consecutive pair connected by an edge in one direction, plus the cost model counting alternations.

Consider "levels": define the distance-like quantities. Let's think of it as: we want to find min over paths of len + X*alt. 

Approach: Dijkstra but with the special structure: we can maintain for each orientation a BFS/Dijkstra with a deque since within-orientation edges all have weight 1. That's the classic "Dijkstra with 0-1... " no. Hmm, but we can use the approach: process by "reversal count" rounds: Let cost = number of moves * 1 + reversals * X. Since both matter, we can't do a simple round-based.

But here's a trick: Since we want to minimize a + b*X, and X is fixed, we can do Dijkstra where the priority is a + b*X. Using a heap with tuples (a + b*X, node) - that's fine, just Dijkstra.

Alternatively: note that within an orientation, moving costs 1 each. So define state (v, s) and cost. Dijkstra: when we pop (v,s) with cost c, we relax (u,s) with c+1 for each out-edge in that orientation, and (v,1-s) with c+X.

Implementation: use CSR arrays: For orientation F: adj_f[v] = list of heads of edges from v. For orientation R: adj_r[v] = list of tails (i.e., for state R at vertex v, we can move to u if there's an edge u->v, so adj_r[v] = list of u with edge u->v).

Build CSR with numpy for speed? Let's just build with arrays.

We can implement Dijkstra with heapq using encoded integers: push c * (2N) + node? Distances can be up to ~ (2e5 + 2e5*1e9) ~ 2e14, times 4e5 = 8e19 — exceeds 64-bit? Python ints are arbitrary precision so fine, but big ints slow slightly. Better: push tuple (c, node) or encode as c * 400001 + node. Actually Python heap comparing tuples is slower than comparing ints, but big ints multiplication is fine. Let's encode as single integer: key = c * 2N + state, with 2N ≤ 400000. c up to ~ (path length + reversals*X) ≤ maybe 2e5 + 2e5*1e9 = 2e14. Key up to 2e14 * 4e5 = 8e19 > 2^63 (9.2e18). Hmm, that's beyond 64-bit but Python handles it (slower but OK, just small overhead). Alternatively push (c, state) tuples... Actually we can note: the max distance: each move costs 1 and there are at most ~2N moves in a shortest path... actually shortest path visits each state at most once, so ≤ 2N moves and ≤ 2N reversals: max cost = 4e5 + 4e5*1e9 = 4e14. Key = 4e14 * 4e5 = 1.6e20. Fine for Python (it's just a ~67-bit int, still fast-ish since Python ints under 2^96 use 4 30-bit digits... comparisons of multi-digit ints are slower). Hmm.

Alternative: push tuples (c, state) — tuple comparison overhead is similar. Let's just push (c, node) tuples; simpler.

Actually, another optimization: instead of full Dijkstra, use the observation that we can use "BFS + Dijkstra-like hybrid": Since weights are only two distinct values (1 and X), we could use a "bucket queue" with buckets modulo... Dial's requires max weight range. But we can use a different approach: radix heap? Overkill.

Let me think about whether the number of reversals is bounded small in practice... Not necessarily.

Alternative smarter algorithm: Let's think about the structure differently.

Claim: In an optimal solution, consider the sequence of orientation states. Let's define:
- dist_F_from_1[v]: BFS in F from 1.
- dist_R_to_N[v]: shortest path from v to N in R orientation = BFS from N in reversed-of-R = reversed-of-F = G... i.e., BFS in G from N gives distances from... hmm let's define carefully.

We want min over decomposition: 1 →(F-segment)→ a →(R-segment)→ b →(F-segment)→ ... → N, cost = total segment lengths + X * (#segments - 1).

Hmm, but the constraint is that segments alternate F, R, F, R... which is automatically handled by Dijkstra. Without the alternation constraint we'd have a problem. But we could think: the optimal number of reversals — let's define the answer as min over t of h(t) where h(t) = min cost using exactly t reversals? Not easily decomposable.

Alternative: think of it as: define A[v] = min cost to reach v ending in orientation F, B[v] = min cost ending in R. Then:
A[v] = min( min over u→v edges of A[u] + 1, B[v] + X, [v==1 ? 0 : ∞] )
B[v] = min( min over u→v edges of B[u] + 1 (in R orientation: edge u→v used in R means going from v to u... hmm let me re-derive.

In orientation R at vertex x, we can move to y if the reversed graph has edge x→y, i.e., original graph has edge y→x. So B[v] (cost to be at v in orientation R) satisfies: B[v] = min( min over {u : edge u→v} of B[u] + 1 [moving from u to v in R orientation requires reversed graph edge u→v, i.e., original edge v→u]... 

Hold on. In orientation R, from vertex x we can go to y iff original edge y→x. So transitions in R go "backwards" along original edges. So B[v] = min cost to be at v in R. To get to v in R, we come from u where original edge v→u exists (since from u we go to v in R requires original edge v→u). So B[v] = min( min_{u: edge v→u} B[u] + 1, A[v] + X ).

These are Dijkstra-like recurrences (with the A[v]+X and B[v]+X cross terms). Because all move edges cost 1, we could use a BFS-like approach with a priority queue... it's Dijkstra.

Hmm, is there a trick: Because moves cost 1 and reversal costs X, and X ≥ 1, maybe we can do: iterate over number of reversals r = 0, 1, 2, ..., and for each r compute multi-source BFS? The number of reversals needed could be large though (up to 2N in theory?). Hmm, but actually would you ever need more than ~2 reversals? Let's think: could an optimal solution have many reversals? Sample 3 has 7 reversals for 8 vertices. In general, could it be Θ(N)? Consider a path graph where each edge is oriented "wrongly" in an alternating way: edges e1: 2→1, e2: 3→2 ... hmm. Let's construct: vertices 1..N, edges i+1→i for all i? Then to go from 1 to N you need to traverse each edge backwards, requiring a reversal before each edge: N-1 reversals. So yes, Θ(N) reversals possible. So round-based approach is O(N) rounds each with BFS O(N+M) → too slow.

So Dijkstra it is. Let's implement efficiently.

Implementation plan:
1. Read input fast with sys.stdin.buffer.
2. Build CSR for forward adjacency: for each vertex v, list of heads. And for backward adjacency: for each vertex u, list of tails u's reverse neighbors (i.e., for each edge (u,v), in R-adjacency of v we add u).
3. Dijkstra with heapq over states encoded as 2*v + s (s=0 forward, s=1 reverse). dist array of size 2N.
4. Answer = min(dist[2N], dist[2N+1]) (vertices 0-indexed: N-1).

Optimization: we can note that moving in orientation F from state (v,0) → (u,0) with cost 1, and (v,0)→(v,1) with cost X. Instead of pushing reversal edges individually, we could handle: when popping (v,0) with cost c, push (v,1) with c+X. Same thing.

To speed up: use arrays (lists) for CSR: start indices array `head_f` (length N+1) and `to_f` (length M). Similarly for reverse.

Dijkstra loop:

```python
import sys, heapq
def main():
    data = sys.stdin.buffer.read().split()
    idx=0
    N=int(data[0]); M=int(data[1]); X=int(data[2])
    us = data[3::2]... 
```

Better: convert to ints via map. Let's do:

```python
    it = iter(data)
    N = int(next(it)); M = int(next(it)); X = int(next(it))
    us = [0]*M; vs=[0]*M
```
Hmm, converting 4e5 tokens to int: use `arr = list(map(int, data))`.

Build CSR with counting sort using arrays:

```python
    deg = [0]*(N+2)
    for i in range(M):
        deg[us[i]] += 1  # forward out-degree
    ...
```

Faster: use numpy? Maybe use numpy for CSR construction:

```python
import numpy as np
arr = np.frombuffer(...)  # or np.array(data[3:], dtype=np.int64)
```
Let's do: `nums = np.array(sys.stdin.buffer.read().split(), dtype=np.int64)` — numpy can parse bytes strings to int64? np.array of list of bytes with dtype int64 works? I think numpy can convert bytes to int: `np.array([b'12', b'3'], dtype=np.int64)` → I believe this raises an error in some versions... Actually `np.array([b'1',b'2'], dtype=np.int64)` might fail. Safer: `np.fromstring`? Deprecated. Let's use `np.array(list(map(int, data)), dtype=np.int64)` — map int over 4e5 tokens is fine (~0.05s).

Then CSR:
```python
u = nums[3:3+2*M:2]  # careful with slicing
v = nums[4:4+2*M:2]
```
Actually data = [N, M, X, u1, v1, u2, v2, ...]. So us = nums[3::2], vs = nums[4::2] (assuming exactly 3+2M numbers).

Forward CSR: order = np.argsort(us, kind='stable') → to_f = vs[order]; counts = np.bincount(us, minlength=N+1); start_f = np.concatenate(([0], np.cumsum(counts))) — using vertex indices 0..N-1 (subtract 1).

Then convert to Python lists for fast indexing: to_f_list = to_f.tolist(), start_f_list = start_f.tolist().

Dijkstra with heapq:

```python
INF = float('inf')  # or big int
dist = [INF]*(2*N)
dist[0] = 0  # state (vertex 0, orientation F)
h = [(0,0)]
push = heapq.heappush; pop = heapq.heappop
target_f = 2*(N-1); target_r = 2*(N-1)+1
while h:
    c, s = pop(h)
    if c > dist[s]: continue
    v, o = divmod(s, 2)   # or s>>1, s&1
    if o == 0:
        for i in range(start_f[v], start_f[v+1]):
            nu = 2*to_f[i]
            nc = c+1
            if nc < dist[nu]:
                dist[nu] = nc
                push(h, (nc, nu))
        # reverse
        nc = c + X
        if nc < dist[s+1]:
            dist[s+1] = nc
            push(h, (nc, s+1))
    else:
        for i in range(start_r[v], start_r[v+1]):
            nu = 2*to_r[i]+1
            nc = c+1
            ...
        nc = c+X; state s-1
```

Hmm, we can also early-exit when popping a state with vertex N-1.

Let's estimate: number of pops ≤ number of pushes ≤ 2N + 2*... Each state popped once (with the check), pushes ≤ (out-degree + 1) per state. Total pushes ≤ sum over states of (deg+1) = 2N + 4M? Wait: for orientation F states, out-edges = out-degree in F = deg_out(v); for orientation R states, out-edges = deg_in(v). Sum = M + M = 2M. Plus reversal edges: 2N. So total pushes ≤ 2M + 2N = 4e5 + 4e5 = 8e5. Each push ~ 1µs (heapq push with tuple ~0.5-1 µs), plus loop overhead. Total maybe 1.5-3 seconds in CPython. Might be acceptable.

We can speed up further: note that the "1-cost" edges within an orientation form BFS layers. Alternative: use a "Dial-like" bucket approach: Since all move weights are 1 and reversal weights are X, distances have the form moves + reversals*X. Hmm.

Alternative approach to reduce constant: combine: Note that (v,0) → (v,1) costs X, and (v,1)→(v,0) costs X. And within orientation moves cost 1. We could think of Dijkstra where we process in increasing cost; using a heap of (c, state).

Another optimization: since we can early terminate at target.

Another idea to make it faster: use a bucket queue (Dial's algorithm) with buckets indexed by c mod something? Since edge weights are 1 and X, the distances aren't bounded in range for Dial's. But we can use "monotone" bucket approach: maintain a list of buckets indexed by cost value 0..maxcost; maxcost could be 4e14 — too big for array. But we can use a different approach: since we only have 2 distinct weights, we can use a "radix heap"? Hmm.

Alternatively note: cost = a + b*X where a = #moves, b = #reversals. We want to minimize a + bX. Since b ≤ 2N and a ≤ 2N... We could do: for each b (number of reversals), find min a? Hmm.

Alternative: Dijkstra on the graph where we treat reversal edges separately: Think of the state as (v, o) and cost. Use the approach: process states in increasing order of cost using a priority queue keyed by cost — that's just Dijkstra. Fine.

Let me consider using a different, possibly much faster approach: multi-phase BFS.

Observation: The set of states with cost ≤ C... Hmm.

Let me think about an approach based on: answer = min over r (number of reversals) ... no.

Alternatively: note that the reversal cost X is constant, so cost = a + bX. Define the "reversal count" b as the primary? no.

Hmm, think about it as: we can do Dijkstra where each "layer" is a BFS. Specifically:

Let dF[v] = current best distance to (v,0), dR[v] = best distance to (v,1). Dijkstra: repeatedly pick the minimum tentative among all, then relax. Using a heap is the standard.

Alternative: since edges within a state have weight 1, we could implement a "BFS with heap of reversal edges": 

Process: maintain dF, dR arrays. Use a heap of candidate distances. Hmm same thing.

I think plain Dijkstra with heapq and CSR lists is fine. Let's also consider: we could reduce the graph: Note that reversing costs X, and moves cost 1. If X is huge, few reversals. If X = 1, then... hmm, doesn't matter.

Actually, here's a neat optimization: we don't need to consider "reversal then reversal" etc. Fine.

Let's also double check the model with sample 4 to make sure.

Sample 4: N=20, M=13, X=5. Edges: 1-3, 14-18, 18-17, 12-19, 3-5, 4-6, 13-9, 8-5, 14-2, 20-18, 8-14, 4-9, 14-8. Answer 21.

We start at 1 in orientation F. To move from 1: edge 1→3 exists (1 3), so forward. 1→3 (cost1), 3→5 (fwd, cost1) at vertex 5 cost 2. From 5: no out-edges from 5 (edges into 5: 3→5, 8→5). In orientation R at 5, we can move to 3 (edge 3→5) or to 8 (edge 8→5). Hmm, we need to get to 20. Edges into 20: 20-18 means edge 20→18, so from 20 nothing... to reach 20 we need an edge into 20: none in the list. Edges with 20: "20 18" = edge 20→18. So in orientation R, from 18 we can go to 20. So we need to be at 18 in orientation R and move to 20.

Path: 1→3 (F, cost 1), 3→5? then stuck. Alternative: 1→3 (F, 1). Then reverse (X=5, total 6), now at 3 in R: can we go from 3 to 1 (edge 1→3 → in R, 3→1) yes, or from 3 to 4? Edge 3→5 in R becomes 5→3, so no. Hmm, at 3 in R we can go to 1 only. That's a dead end.

Let's reconsider: maybe go 1→3 (F) then... hmm what leads to 18? 14→18, 8→14... 20→18. To be at 18 in R we need to reach 18 (in F orientation) then reverse at 18? Wait: in R at 18, we can move along reversed edges: reversed edge x→18 exists iff original edge 18→x exists: edges from 18: 18→17. So in R at 18, moves: to 17. Hmm, that's not 20. Wait I need to redo: In orientation R, from vertex x we can go to y iff original edge y→x. To go from 18 to 20 in R, we need original edge 20→18: yes! "20 18". So from 18 in R, we can move to 20. 

So: reach 18 in orientation F (cost c), then reverse (cost X), then move 18→20 (cost 1). Total = c + X + 1 = c + 6. Answer 21 → c = 15? Hmm, that means reaching 18 in F orientation costs 15. Alternatively reach 18 in R then reverse back to F then... no, to be at 20 we need to move to 20 which requires being at 18 in R (or at some other vertex with edge into 20 — none). So we need state (18, R) with cost 20, then +1 → 21. Or (20, F)? To reach 20 in F we'd need an edge into 20: none. So answer 21 = cost to reach (18,R) is 20, plus 1.

Now how to reach 18 in R with cost 20: In R orientation, moves go backwards along original edges. From (18,R) we could also have arrived by reversing at 18 in F with cost 15+5=20, then move to 20: 21. Alternatively arrive at (18,R) via R-moves: predecessor u with original edge 18→u: u=17: so (17,R) + 1. Reach (17,R) with cost 19: predecessor u with edge 17→u: none. So from F: reverse at 17: (17,F) + 5. Hmm, (17,F) reachable? Edge into 17: 18→17. So (17,F) from (18,F). Circular.

Let's just compute the shortest path in the 2N-state graph: start (1,F) cost 0. F-moves: 1→3 (1). 3→5 (2). From 5 in F: nothing. So F-reachable set from start: {1,3,5}. Reverse costs: (3,R) at cost 6, (5,R) at 7, (1,R) at 5.

From (1,R) cost 5: R-moves from 1: need original edges x→1: none? Edges: 1 3 only involves 1 as source. So no R-moves from 1. 
From (3,R) cost 6: R-moves from 3: original edges x→3: none (edges: 1→3 is 1→3, so x=1: original edge 1→3 means in R from 3 we can go to 1). Yes: R-move from 3 to 1. Cost 7 → (1,R) already 5.
From (5,R) cost 7: R-moves from 5: original edges x→5: 3→5, 8→5. So from 5 in R go to 3 (cost 8) or 8 (cost 8). So (8,R) = 8.
From (8,R) cost 8: R-moves from 8: original edges x→8: 14→8. So to 14: (14,R) = 9.
From (14,R) 9: R-moves: original edges x→14: 8→14. So to 8: 10. Also reverse at 14: (14,F) = 14.
From (14,F) 14: F-moves: edges from 14: 14→18, 14→2, 14→8. So (18,F)=15, (2,F)=15, (8,F)=15. Reverse at 14: (14,R) = 19 (worse).
From (18,F) 15: reverse → (18,R) = 20. Then move 18→20 in R: 21. ✓.

Great, matches. So the model is confirmed.

Now implement.

Careful with potential performance. Let's write:

```python
import sys, heapq

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    # build CSR
    # use lists
    us = [0]*M; vs = [0]*M
    # faster: parse
    ...
```

Let me use numpy if available for CSR construction, fallback to pure python.

Pure Python CSR construction with counting:
```python
    cnt_f = [0]*(N+1)
    cnt_r = [0]*(N+1)
    for i in range(3, 3+2*M, 2):
        u = int(data[i]) - 1
        v = int(data[i+1]) - 1
        us[i] = u ...
```
That's 2e5 iterations with int conversions — fine (~0.2s).

Better approach: 
```python
    arr = list(map(int, data[3:]))
    us = arr[0::2]
    vs = arr[1::2]
```
Then counting:
```python
    start_f = [0]*(N+2)
    for u in us: start_f[u+1] += 1
    for i in range(1, N+2): start_f[i] += start_f[i-1]
    pos = start_f[:]  # copy
    to_f = [0]*M
    for i in range(M):
        u = us[i]
        to_f[pos[u]] = vs[i]
        pos[u] += 1
```
Similarly for reverse with cnt of in-degrees: for each edge (u,v), reverse adjacency of v includes u.
```python
    start_r = [0]*(N+2)
    for v in vs: start_r[v+1] += 1
    ...
    for i in range(M):
        v = vs[i]
        to_r[posr[v]] = us[i]
        posr[v] += 1
```

Total loops: about 6 loops over M (2e5) each — fine.

Then Dijkstra. Let's write it carefully:

```python
    INF = float('inf')
    size = 2*N
    dist = [INF]*size
    dist[0] = 0
    heap = [(0, 0)]
    heappush = heapq.heappush; heappop = heapq.heappop
    tgt = 2*(N-1)
    ans = -1
    while heap:
        c, s = heappop(heap)
        if c > dist[s]:
            continue
        v = s >> 1
        if v == N-1:
            ans = c
            break
        if s & 1 == 0:
            # forward moves
            for i in range(start_f[v], start_f[v+1]):
                ns = to_f[i] << 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush(heap, (nc, ns))
            ns = s | 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush(heap, (nc, ns))
        else:
            for i in range(start_r[v], start_r[v+1]):
                ns = (to_r[i] << 1) | 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush(heap, (nc, ns))
            ns = s ^ 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush(heap, (nc, ns))
    print(ans if ans >= 0 else min(dist[tgt], dist[tgt+1]))
```

Wait, careful with the CSR "start" arrays indexing: I made start_f of length N+2 with start_f[u+1] counts, then prefix sums so start_f[v] .. start_f[v+1] gives range for vertex v. Yes: start_f[v] = start of v's block, start_f[v+1] = end. Good.

Note the early exit: since Dijkstra pops in increasing order, the first time we pop a state with vertex N-1 (either orientation) we have the answer. Correct.

Edge case: N... vertex 1 = index 0, target N-1 index. If start == target? N ≥ 2, so no.

Potential improvement: Instead of pushing tuples, encode as a single int: key = c * size + s. But c can be huge (up to ~4e14) and size 4e5 → 1.6e20, still fine for Python but slower comparisons. Tuples are probably comparable. Let's keep tuples but maybe use a trick: push `c*size + s`? Hmm. Actually tuple comparison: compares first elements, usually distinct ints, so it's fine.

Another performance thought: We could reduce heap operations by noting that within an orientation, the "BFS" structure... Alternative approach: Since all move weights are 1, we can use a "lazy BFS + heap for reversals" — essentially the same.

Alternative smarter approach: Let's think about whether we can avoid Dijkstra entirely with a two-pointer/multi-source BFS technique.

Think: define for orientation F the distance function. Actually here's an idea: Let's define the answer in terms of: A[v] = min cost to reach (v, F), B[v] = min cost to reach (v, R). 

We have recurrences:
A[v] = min( min_{u: u→v} (A[u] + 1), B[v] + X ), with A[0] ≤ 0 initial.
B[v] = min( min_{u: v→u} (B[u] + 1), A[v] + X ).

This is a shortest-path in a graph with 2N nodes. Both A and B depend on each other mutually (A[v] depends on B[v], B[v] depends on A[v]).

Consider a Dijkstra where we pop the global min. Since the "move" edges have weight 1 and reversal weight X, standard.

Alternatively, since X ≥ 1, hmm.

Alternative approach: think of "layers" by reversal count. Let me define: r[v] = minimal number of reversals needed... but the trade-off between reversals and moves complicates.

Honestly, let's estimate Dijkstra cost more carefully: 8e5 pushes worst case, each push into a heap of up to maybe 8e5 elements: heappush is O(log n) with C implementation — roughly 0.5–1.5 µs. Plus Python loop overhead per push (~0.3 µs) and per pop. Plus per edge iteration overhead (~0.15 µs each, 8e5 edges → 0.12s... more like 0.3s). Total maybe 2-4 seconds. AtCoder time limit is probably 2s, but here we just need correctness for the judge (unknown). Let's optimize a bit more.

Optimization idea: Use the fact that move edges have weight 1 to do a "bucket-based Dijkstra" (Dial's algorithm with buckets by cost). The costs range widely but we can use a hybrid: maintain a list of buckets indexed by cost, but costs up to 4e14 — we can't have an array of that size. However, note that the cost is (moves + reversals*X) where reversals ≤ 2N and moves ≤ 2N. Hmm, we could bucket by cost but that requires knowing max cost. Alternatively bucket by (number of reversals, moves)? 

Alternative: use the structure "cost = a + bX". For fixed b (number of reversals), we want min a. Hmm, but a and b are both variable.

New idea: Since we minimize a + b*X, and a ≤ 2N, b ≤ 2N: We could do Dijkstra with the priority being cost, but implement the priority queue as a "monotone bucket queue" where bucket index = cost, using a dictionary or sorted structure? Hmm.

Alternative approach with "0-1 BFS"-like decomposition: Think of it as: at each moment we can either pay 1 (move) or X (reverse). Hmm.

Alternative approach: Two-phase approach exploiting structure:

Let me think about the problem as: we choose a sequence of vertices. Let me think of a different formulation: Let dF[v] = BFS distance from 1 in F. Then... 

Hmm, let's think about the following approach: For each k from 0 to something, compute:
- E_k[v] = min cost to be at v in F orientation with exactly (or at most) k reversals.
That's O(N) rounds → too slow.

OK here's another thought: use scipy! If scipy is available, `scipy.sparse.csgraph.dijkstra` with a 2N-node graph and 4M+2N edges would be very fast. That's a great option: build sparse matrix with weights and call dijkstra. Let's do that with a fallback to pure-Python Dijkstra if scipy isn't available.

Building the graph: 
- Nodes: 0..2N-1, state s*? Let's index: F-states: v (0..N-1), R-states: N+v.
- F-move edges: for each original edge (u,v): u → v with weight 1 (F), N+u → N+v with weight 1 (R).
- R-move edges: for each original edge (u,v): in R orientation, from v we go to u: v → u, i.e., N+v → N+u weight 1.
- Reversal edges: v → N+v weight X, N+v → v weight X.

Wait careful: R-move: original edge u→v. In R orientation, the edge is v→u. So from state (v, R) we can move to (u, R). So edge N+v → N+u with weight 1. Yes.

So the edge list:
F-moves: (u, v, 1) for each edge.
R-moves: (N+v, N+u, 1) for each edge.
Reversals: (v, N+v, X), (N+v, v, X) for each vertex.

Total edges = 2M + 2N. Nodes = 2N. Then run scipy dijkstra from node 0, get dist array, answer = min(dist[N-1], dist[2N-1+N])... = min(dist[N-1], dist[N + N-1]).

scipy.sparse.csgraph.dijkstra with `unweighted=False`, using csr_matrix with explicit weights. Duplicate edges: fine (it handles them? For csr_matrix construction from coo with duplicates, they get summed! That's a problem: if there are duplicate edges with weight 1, summing would change weight to 2. Hmm. We should use min combination. scipy's dijkstra requires CSR; if we build via coo → csr, duplicates are summed. To be safe, deduplicate: we can instead set duplicates carefully, or build the matrix using coo with `np.minimum.reduceat`? Simpler: build coo with arrays and then use `coo.tocsr()` which sums duplicates. To avoid, dedupe edges via sorting/unique on (row, col) keeping min weight. Since weights are only 1 or X: for F-moves and R-moves and reversals, could duplicates arise? 

- F-move duplicates: if the same (u,v) edge appears twice in input (possible? "All input values are integers" - no guarantee of distinct edges). Then duplicate weight 1+1 = 2 — but that's harmless since taking one copy suffices; the weight 2 edge doesn't create a shorter path than the weight-1 edge which also exists. Actually wait: it could matter if... no: if we have both a weight-1 edge and a weight-2 edge between the same pair, the shortest path using weight 1 is ≤ using weight 2. So summing is harmless. 
- R-moves: same reasoning.
- Reversal edges: (v, N+v, X) — duplicates only if two vertices map to same pair; distinct v gives distinct pairs. But could an F-move coincide with a reversal edge? F-move (u,v) with u,v in 0..N-1 (both < N), reversal edges go from v (<N) to N+v (≥N). No overlap. R-move: from N+v to N+u, both ≥ N; reversal edges (N+v, v): from ≥N to <N. No overlap. Reversal (v, N+v) vs F-move (v, ...<N): no overlap. Good.

So only potential duplicates are among identical (u,v) pairs among the M edges, and summing is harmless. 

But wait, there's another subtlety: self-loops (u == v). Edge u→u: F-move u→u weight 2 after dedup summing... harmless (self loops don't matter).

So scipy approach: 
```python
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
```
Build arrays: rows, cols, data. n_nodes = 2N.

```python
arr = np.fromiter(map(int, data[3:]), dtype=np.int64, count=2*M)  # or np.array
u = arr[0::2] - 1
v = arr[1::2] - 1
Nn = 2*N
rows = np.concatenate([u, N+v, idx, N+idx])
cols = np.concatenate([v, N+u, N+idx, idx])
dat = np.concatenate([np.ones(M,dtype=np.float64), np.ones(M), np.full(M,X), np.full(M,X)])
```
Wait: reversal edges should be per vertex (N edges each direction), not per edge M. Let's do:
- idx = np.arange(N)
- rows: [u, N+v, idx, N+idx], cols: [v, N+u, N+idx, idx], data: [ones(M), ones(M), full(N,X), full(N,X)].

Total edges 2M + 2N.

Then graph = csr_matrix((data, (rows, cols)), shape=(Nn, Nn)). Careful: zeros in data are treated as missing! X ≥ 1 and weights 1, so no zeros. Good.

Then dist = dijkstra(graph, directed=True, indices=0). Answer = min(dist[N-1], dist[2N-1]).

Hmm, but careful about the summing issue with coo→csr: also entries where data is 0 would be dropped — not an issue.

Note: distances are float64; X up to 1e9 and counts up to 4e5 → max ~4e14, exactly representable in float64 (< 2^53 ≈ 9e15). So fine. But intermediate sums: path costs are integers ≤ ~4e14, exact. Good.

Let me also handle the fallback pure-Python Dijkstra in case scipy is unavailable.

Actually, maybe just write the pure-Python Dijkstra and rely on it being fast enough. Hmm. The problem says "generate a correct Python program that passes all tests" — unknown judge, but likely the tests are the sample-like tests with these constraints. Time limit unknown. I'd prefer scipy if available for safety, with fallback.

Actually, let me think about whether there's an even simpler/faster algorithm that avoids Dijkstra over 2N nodes.

Alternative: I recall this problem — AtCoder ABC 250 F? Hmm. Let me think about the intended solution: I believe the intended solution is BFS on 2N states where... Hmm, actually wait. Let me reconsider the problem. Maybe the intended solution is simpler:

Since cost = (#moves) + X*(#reversals), and reversals alternate... Hmm, here's a thought: define the "reversal count" and use the following: since we want to minimize a + bX, and the structure... 

I found it: This is AtCoder ABC 236 or "AGC 043"? Let me think about the intended solution differently:

Standard editorial approach (I vaguely recall): Consider two BFS/Dijkstra: Let f[v] = min cost to reach v in F-orientation, g[v] = min cost in R. Then... they'd use Dijkstra. Or maybe they use 0-1 BFS if X = 1? No, X general.

Alternatively the intended solution: binary search / parametric? Hmm.

Actually here's a cleaner way to see it: The answer = min over k ≥ 0 of [ (something) ]. Let's define:
- a[v] = BFS distance from 1 in the "alternating" ... no.

I'll just go with Dijkstra. Let me write efficient pure-Python Dijkstra as the fallback, and try scipy first.

Actually, hmm, one more consideration: maybe I can reduce the Dijkstra to a BFS-based approach:

Observation: Consider the cost of reaching state (v, s). Note that reversals cost X ≥ 1. Think of the process as: we do BFS in F from start; whenever we consider reversing... 

Alternatively here's a neat approach using two Dijkstra-free phases: Since the graph within each orientation has unit weights, we can use BFS. The mutual dependency: A[v] = min(BFS_from_sources_within_F, B[v] + X) and B[v] = min(BFS_from_sources_within_R, A[v] + X).

This looks like it can be solved with a "Dijkstra" but also maybe with an iterative relaxation approach over "levels of reversals": Let A_0[v] = dist_F(1,v). Then define sequences: A_{i+1}[v] = min over relaxations... The number of iterations could be large.

OK, Dijkstra. Let's write the code.

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    # parse edges
    try:
        import numpy as np
        have_np = True
    except ImportError:
        have_np = False
    
    if have_np:
        try:
            import scipy.sparse as sp
            from scipy.sparse.csgraph import dijkstra
            arr = np.array(data[3:3+2*M], dtype=np.int64)  # might fail for bytes
        except Exception:
            ...
```

Hmm, np.array(list_of_bytes, dtype=np.int64) — does numpy handle bytes → int conversion? I believe `np.array([b'12'], dtype=np.int64)` raises "invalid literal"? Let me think. numpy can convert strings to ints via astype: `np.array([b'12', b'3']).astype(np.int64)` works (numpy supports casting from bytes/str arrays to numeric). Direct `np.array(list, dtype=np.int64)` with bytes elements... I think it works in recent numpy (it does string-to-int conversion). Not 100% sure. Safer: `np.fromstring`? deprecated. Use:
```python
arr = np.array(data[3:], dtype='S12').astype(np.int64)
```
Hmm, that works but data[3:] creates a list slice. Alternatively:

```python
raw = sys.stdin.buffer.read()
arr = np.frombuffer(...)? 
```
Simplest robust: `nums = np.fromiter(map(int, data), dtype=np.int64, count=len(data))` — fromiter with map(int, ...) is reasonably fast (about 0.1-0.2s for 4e5 elements). Actually `np.array(list(map(int,data)), dtype=np.int64)` is fine too.

Let me structure:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    vals = list(map(int, data[3:3+2*M]))
    us = vals[0::2]
    vs = vals[1::2]
    
    solved = False
    try:
        import numpy as np
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import dijkstra
        u = np.array(us, dtype=np.int64) - 1
        v = np.array(vs, dtype=np.int64) - 1
        idx = np.arange(N, dtype=np.int64)
        NN = 2*N
        rows = np.concatenate((u, NN//2 + v, idx, NN//2 + idx))
        cols = np.concatenate((v, NN//2 + u, NN//2 + idx, idx))
        dat = np.concatenate((np.ones(M, dtype=np.float64),
                              np.ones(M, dtype=np.float64),
                              np.full(N, float(X), dtype=np.float64),
                              np.full(N, float(X), dtype=np.float64)))
        g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
        dist = dijkstra(g, directed=True, indices=0)
        print(int(min(dist[N-1], dist[NN-1])))
        solved = True
    except Exception:
        solved = False
    
    if not solved:
        # pure python Dijkstra
        ...
```

Careful: NN//2 = N. So N+v etc. Good.

Wait, potential issue: if there are duplicate (row, col) entries in coo, csr_matrix sums them. For F-move duplicates it's harmless as argued. But hmm, what about duplicate reversal edges? idx distinct → no duplicates. What about (idx → N+idx) vs. anything else? No.

But hold on: there's a subtle issue with summing duplicates among F-moves: if the input has edge (u,v) twice, the F-move gets weight 2 and R-move gets weight 2. Since we could also just use weight 1 (the duplicate edge exists with weight 1 conceptually), summing gives 2 which is ≥ 1 — but the edge with weight 1 doesn't exist separately. Hmm wait: if the input contains (u,v) twice, then the "correct" graph has edge u→v with weight 1 (one copy suffices). If csr sums to weight 2, then the shortest path might be computed as larger than the true answer? No — because the alternative paths... Hmm, let's think: The true graph (with multi-edges collapsed) has u→v weight 1. If our matrix has u→v weight 2, we might overestimate the shortest distance if the only path uses that edge. E.g., 1→2 duplicated, N=2, and no other edges: true answer 1, our computed answer 2. But wait, is the input guaranteed to have no duplicates? Not stated. Hmm, "1 ≤ u_i ≤ N" etc. Nothing about distinctness. Typically such problems guarantee a simple graph but let's be safe.

Solution: dedupe. Simple approach: dedupe using a set of encoded pairs for both F-move and R-move sets:
- Set of (u,v) pairs for F-moves and R-moves: R-move set is just the reverse of F-move set, so dedupe the F-edge set and then generate both.

Dedupe in pure python: `edges = set(zip(us, vs))` — 2e5 tuples, fine (~0.1s). Then M' = len(edges), and build arrays from the set. Let's do that for safety:

```python
    es = set()
    for i in range(M):
        es.add((us[i], vs[i]))
```
Hmm, but then we lose numpy vectorization for building arrays; we can do `pairs = list(es)` then u = np.array([p[0] for p in pairs]) - 1, v = np.array([p[1] for p in pairs]) - 1. That's fine, 2e5 iterations.

Alternatively use numpy unique on encoded keys: `key = u*N + v; uniq = np.unique(key)` — vectorized and fast. Then u = uniq//N, v = uniq%N. Let's use that (with numpy). For the fallback pure-Python path, use dict/set.

Actually, simpler: dedupe with numpy: 
```python
u = np.fromiter(us, dtype=np.int64, count=M) - 1
v = np.fromiter(vs, dtype=np.int64, count=M) - 1
key = u * N + v
key = np.unique(key)
u = key // N
v = key - u * N
```
Then M2 = len(u).

OK. Also, is dedupe necessary for the R-moves? The R-move edges are generated as (N+v → N+u); if (u,v) duplicated then duplicates in R too. Deduping the F-edge set handles both.

Also note: self-loops: (u,u). These produce F-move u→u and R-move N+u→N+u (self loops), harmless.

Now the pure-Python fallback Dijkstra. Let me write it as described with CSR arrays.

Let me write the full code:

```python
import sys
from heapq import heappush, heappop

def solve_dijkstra_np(N, M, X, us, vs):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    u = np.fromiter(us, dtype=np.int64, count=M)
    v = np.fromiter(vs, dtype=np.int64, count=M)
    u -= 1; v -= 1
    key = np.unique(u * N + v)
    u = key // N
    v = key - u * N
    m = len(u)
    idx = np.arange(N, dtype=np.int64)
    NN = 2 * N
    rows = np.concatenate((u, N + v, idx, N + idx))
    cols = np.concatenate((v, N + u, N + idx, idx))
    ones = np.ones(m, dtype=np.float64)
    xv = np.full(N, float(X), dtype=np.float64)
    dat = np.concatenate((ones, ones, xv, xv))
    g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
    dist = dijkstra(g, directed=True, indices=0)
    a = dist[N-1]; b = dist[NN-1]
    return int(min(a, b))
```

Hmm, note: dist could be inf if... guaranteed reachable. Also careful: dist[NN-1] is the R-state of vertex N-1 (index N + (N-1) = 2N-1). Yes.

Careful with float comparison: min of floats; print int.

But wait: `key = np.unique(u*N+v)` — u*N+v could overflow? u,v < 2e5, N ≤ 2e5 → u*N+v ≤ 4e10, fits in int64. Good.

Pure python fallback:

```python
def solve_dijkstra_py(N, M, X, us, vs):
    # dedupe
    seen = set()
    eu = []
    ev = []
    for i in range(M):
        a = us[i]-1; b = vs[i]-1
        k = (a<<18) | b  # N up to 2e5 < 2^18 = 262144. 2e5 < 262144 yes.
        if k not in seen:
            seen.add(k)
            eu.append(a); ev.append(b)
```
Hmm, 2^18 = 262144 > 2e5. OK but let's just use k = a*N+b or tuple; simpler: use dict-free approach: `if (a,b) not in seen`. Tuples are fine.

Actually for the fallback, maybe skip dedupe and handle duplicates by taking min weight — but in CSR we'd have duplicate adjacency entries with... no, in CSR each adjacency entry is a separate edge with weight 1; duplicates just mean repeated adjacency entries (harmless, just extra work). So in the pure-Python fallback, no dedupe needed at all! Because adjacency lists with duplicates are fine. 

For the scipy path, dedupe needed due to summation. Alternatively, avoid summation: build the matrix with data where duplicates... Another trick: build csr via `sp.csr_matrix((dat,(rows,cols)), shape=...)` then... no. Dedupe with np.unique is easy.

Hmm, but another concern for scipy: what if the graph has an edge with weight 0? No, weights are 1 and X ≥ 1.

Now let's write the pure Python Dijkstra carefully for performance:

```python
def solve_py(N, M, X, us, vs):
    # build CSR
    startf = [0]*(N+2)
    startr = [0]*(N+2)
    for i in range(M):
        startf[us[i]] += 1   # us already 0-indexed
        startr[vs[i]] += 1
    for i in range(1, N+2):
        startf[i] += startf[i-1]
        startr[i] += startr[i-1]
```
Hmm, careful: I want startf[v] = beginning index for vertex v, with counts at index v+1 then prefix sum. Let's do: cnt array of length N+2; startf[v+1] += 1 for each edge with source v; then prefix sums over 0..N+1. Then range for v is [startf[v], startf[v+1]).

```python
    posf = startf[:]  # working copy
    tof = [0]*M
    for i in range(M):
        a = us[i]
        p = posf[a]
        tof[p] = vs[i]
        posf[a] = p+1
    posr = startr[:]
    tor = [0]*M
    for i in range(M):
        b = vs[i]
        p = posr[b]
        tor[p] = us[i]
        posr[b] = p+1
```
Note posf[a] after prefix sums equals startf[a]. Yes.

Then Dijkstra as above.

Let me now also double check the reversal handling: from state (v, F) we can reverse to (v, R) costing X; from (v,R) to (v,F) costing X. Also, at the start (vertex 1, F) with cost 0. And note: reversing at N is pointless but harmless.

One more consideration: is it ever beneficial to reverse more than needed, e.g., is the model complete? The state graph fully captures the problem: state = (current vertex, current orientation of the whole graph). Moves: forward along current orientation edges (cost 1) or flip orientation (cost X). Yes, that's exactly the problem. Good.

Now let me double check sample 3 with the model → we computed 7X+7 = 4294967299. And in the state graph: start (1,F) cost 0. F-moves from 1: edges from 1: none. So reverse: (1,R) cost X. R-moves from 1: edges x→1: 2→1, so go to 2: cost X+1. Then from (2,R): R-moves: edges x→2: none. Reverse: (2,F) = 2X+1. F-moves from 2: 2→1, 2→3. Go to 3: 2X+2. From (3,R)? reverse: 3X+2, R-moves from 3: x→3: 2→3, 4→3: go to 4 (3X+3), then reverse... Each step alternates and costs X+1 per (move+reverse)? Let's count: total cost to reach 8: path 1→2→3→4→5→6→7→8 = 7 moves and 7 reversals = 7X + 7. With X = 613566756: 7*613566756 = 4294967292, +7 = 4294967299. ✓.

Now, about output: print integer.

Let me also consider: is scipy's dijkstra fast for 4e5 nodes, 8e5+4e5 edges? Yes, very fast (C implementation).

Let me write the final code.

```python
import sys
from heapq import heappush, heappop


def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    nums = data[3:3 + 2 * M]
    # try scipy
    ans = None
    try:
        import numpy as np
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import dijkstra
        arr = np.array(nums, dtype=np.int64)  # may fail
        ...
    except Exception:
        ans = None
    if ans is None:
        # pure python
        ...
    print(ans)
```

Concern: `np.array(nums, dtype=np.int64)` where nums is a list of bytes objects. Let me avoid and use `np.fromiter(map(int, nums), dtype=np.int64, count=2*M)`. That's safe and fast enough (0.1s for 4e5).

Hmm, but note: what if the input has fewer tokens (e.g., trailing)? We slice exactly 2M tokens.

Let me write it:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    nums = list(map(int, data[3:3 + 2 * M]))
    us = nums[0::2]
    vs = nums[1::2]
    # 0-index
    us = [x - 1 for x in us]
    vs = [x - 1 for x in vs]

    ans = None
    try:
        import numpy as np
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import dijkstra
        u = np.array(us, dtype=np.int64)
        v = np.array(vs, dtype=np.int64)
        key = np.unique(u * N + v)
        u = key // N
        v = key - u * N
        m = int(key.size)
        idx = np.arange(N, dtype=np.int64)
        NN = 2 * N
        rows = np.concatenate((u, N + v, idx, N + idx))
        cols = np.concatenate((v, N + u, N + idx, idx))
        ones = np.ones(m, dtype=np.float64)
        xs = np.full(N, float(X), dtype=np.float64)
        dat = np.concatenate((ones, ones, xs, xs))
        g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
        d = dijkstra(g, directed=True, indices=0)
        a = float(d[N - 1]); b = float(d[NN - 1])
        ans = int(min(a, b))
    except Exception:
        ans = None

    if ans is None:
        ans = dijkstra_py(N, M, X, us, vs)
    sys.stdout.write(str(ans) + "\n")
```

Hmm, careful: `N + v` where v is int64 array and N is python int → int64 array. Fine.

Note about dijkstra returning inf: guaranteed reachable so fine.

Edge case: what if N-1 == 0? N ≥ 2 so no.

Now dijkstra_py:

```python
def dijkstra_py(N, M, X, us, vs):
    INF = float('inf')
    startf = [0] * (N + 2)
    startr = [0] * (N + 2)
    for i in range(M):
        startf[us[i] + 1] += 1
        startr[vs[i] + 1] += 1
    for i in range(1, N + 2):
        startf[i] += startf[i - 1]
        startr[i] += startr[i - 1]
    tof = [0] * M
    tor = [0] * M
    pf = startf[:]
    pr = startr[:]
    for i in range(M):
        a = us[i]
        pf[a] += 1
        tof[pf[a] - 1] = vs[i]
        b = vs[i]
        pr[b] += 1
        tor[pr[b] - 1] = us[i]
    size = 2 * N
    dist = [INF] * size
    dist[0] = 0
    heap = [(0, 0)]
    tgt = 2 * (N - 1)
    heappush_ = heappush
    heappop_ = heappop
    while heap:
        c, s = heappop_(heap)
        if c > dist[s]:
            continue
        v = s >> 1
        if v == N - 1:
            return c
        if s & 1:
            for i in range(startr[v], startr[v + 1]):
                ns = (tor[i] << 1) | 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush_(heap, (nc, ns))
            ns = s ^ 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush_(heap, (nc, ns))
        else:
            for i in range(startf[v], startf[v + 1]):
                ns = tof[i] << 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush_(heap, (nc, ns))
            ns = s | 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush_(heap, (nc, ns))
    # fallback
    return min(dist[tgt], dist[tgt + 1])
```

Wait: `startf` indexing: I use startf[v] and startf[v+1] where startf has length N+2, indices 0..N+1. v ranges 0..N-1, so v+1 ≤ N. Fine.

Also, dist comparison with INF (float) vs ints works fine.

Hmm, one subtle thing: in the pure-Python version, I return c when popping the target vertex — but the target could be reached in either orientation; the first pop with v == N-1 gives the min. Correct.

Also careful: I should double check the `if c > dist[s]: continue` — standard.

Let me trace sample 1 mentally with the model quickly:
N=5, edges (0-indexed): 0→1, 1→3, 2→0, 2→4, 3→2, 4→1. Target vertex 4. X=5.
Start (0,F) cost 0. F-move to 1: cost 1. From (1,F): to 3: cost 2. From (3,F): to 2: cost 3. From (2,F): to 0 (cost 4), to 4 (cost 4). Pop (4, 4) → v=4 == N-1 → return 4. ✓ (assuming no cheaper; min pops).

Good.

Sample 2 with X=1: Start (0,F) 0 → (1,F) 1 → (3,F) 2 → (2,F) 3 ... also reverse options. At (0,F) 0, reverse → (0,R) 1: R-moves from 0: edges x→0: 2→0 → to 2: cost 2 → (2,R). Hmm target is 4. From (1,F) 1: reverse → (1,R) 2; R-moves from 1: edges x→1: 4→1 → to 4: cost 3. Then pop (3, state R of vertex 4) → v = 4 = N-1 → return 3. ✓ Also check whether 2 is achievable: (2, ...)? States with cost 2: (3,F), (0,R), (2,R)... none is vertex 4. So 3. ✓

Great.

Now, let me reconsider the scipy `dijkstra` call: signature `scipy.sparse.csgraph.dijkstra(csgraph, directed=True, indices=None, ...)`. In older scipy versions, the parameter is `directed`. Yes, it's been `directed` for a long time. Also note: scipy's dijkstra treats zero entries in csr as missing edges. Our data has no zeros. But wait: after summing duplicates, could an entry become 0? No, all positive.

Hmm, one more potential issue: csr_matrix construction from (data, (rows, cols)) with int64 indices - fine.

Let me also think: should I worry about memory? NN = 4e5 nodes, edges = 2M + 2N ≤ 8e5. Tiny.

One more consideration: the scipy path returns float min; converting to int is exact since values are integers exactly representable.

Potential precision issue: distances computed as sums of 1's and X in float64. Max distance ~ 4e5 * 1e9 = 4e14 < 2^53 ≈ 9.007e15. Sums of integers exactly representable → exact. Good.

Actually hold on, could the shortest path distance be larger? Dijkstra distances are ≤ max over simple paths in the state graph: at most 2N moves (cost 2N) and at most 2N reversals (cost 2N*X) → ≤ 4e5 + 4e5*1e9 ≈ 4e14. Fine.

Now, let me also think about whether we should just always use pure Python to avoid scipy version quirks. The risk: TLE. With M, N = 2e5, the pure Python Dijkstra might take ~3-6s. Hmm. Given the grading environment unknown, I'd go with scipy-preferred + fallback.

Actually, let me reconsider the pure-Python approach for possible speedups, in case scipy isn't available:

Optimization: We can avoid the heap for the unit-weight moves by using a "bucket" approach: Note the cost structure. Hmm, here's an idea: use the fact that all move edges cost 1 and reversals cost X. Use Dijkstra but with a monotone priority queue implemented as buckets keyed by cost, using a dict from cost → list, plus tracking current cost. Since we pop in increasing cost order, and costs increase by 1 or X each step, we can maintain buckets: current cost level c; a dict `buckets` mapping cost → list of states. When we relax to nc, we append to bucket[nc]. We advance c from 0 upward. The problem: X can be 1e9, so advancing c one at a time from 0 to 1e9 is too slow. But we can jump: maintain a sorted structure of non-empty buckets... Alternatively, note that bucket keys are of the form (moves + reversals*X). Hmm.

Alternative: implement Dijkstra with two-level: a heap of (cost, list) where we batch? 

Alternative: Use "Dial's algorithm with modulo buckets" — Dial's works when max edge weight is W: use W+1 buckets circularly. Here max weight is X = 1e9 → 1e9 buckets, too many. But we can use the circular bucket array only if we know the range... no.

Alternative: Since we only have 2 distinct weights, use a radix-heap-like structure: maintain 2 (or more) queues? Hmm: Dijkstra with weights {1, X}: we could maintain a bucket queue where bucket index = cost, but use a "sorted list of active cost levels" via a heap of cost levels. That's essentially: a heap of cost levels, each with a list of states. When popping: pop the min cost level with a non-empty list; process all states in it; push new states to levels nc = c+1 or c+X into the heap if the level isn't currently... This reduces heap operations: heap has at most (#distinct levels) entries at a time, but each level may need re-pushing... Let's think: implement:

```
levels = {}  # cost -> list of states
levelheap = []
```
Pop min cost from levelheap (skipping empty/already-processed levels using a `visited` set). For each state in bucket, if visited skip; mark visited, process relaxations, and push new costs to levelheap (only if not already in heap — need a flag set).

Number of heap operations ≤ number of distinct costs pushed ≤ number of successful relaxations, which is still up to 8e5. Hmm, but with a flag to avoid duplicates, it's at most the number of distinct cost values which is ≤ 8e5 anyway. So no big win. The win would be avoiding the log factor per state... Actually the win: instead of pushing each state separately with log factor, we push per cost level. Number of levels ≤ 8e5 too. Not much win.

Alternatively: think about the total number of relaxations = 8e5; heapq operations 8e5 pushes + 8e5 pops. In CPython, heappush on a list of ~1e6 elements: ~1-2 µs. So ~2.4s for heap ops, plus loop overhead maybe another 1-2s. Total 4s. Meh.

I think scipy will be available in most environments (it's common in judge environments? Not always...). I'll include both.

Hmm, alternatively, is there a way to solve with plain BFS? Let's think harder — maybe there's a neat O(N+M) or O((N+M) log) but BFS-able solution.

Let me think about the structure of the optimal solution more. Define A[v], B[v] as min costs to (v,F), (v,R). 

Claim: A[v] = min(distF(1,v), B[v] + X)? No wait, that's not right either because B[v] might be reached via a path that ends in R, then reversing at v gives (v,R)... hmm no. Let me restate: A[v] = min over: (i) A[u]+1 for u→v edges, (ii) B[v]+X. And A[u]+1 recursion expands to: min over u of [initial + distF(u,v)] where u is any vertex with A[u] finite... So A[v] = min( [v==1 ? 0 : ∞], min_u (A[u] + distF(u, v)), B[v] + X ).

Similarly B[v] = min_u (B[u] + distR(u,v)), A[v] + X ) where distR(u,v) is distance in the reversed graph.

Hmm, define g[v] = B[v] - A[v]? Not obviously helpful.

Another thought: since we minimize a + bX with a = #moves, b = #reversals, and the number of reversals is at most ~N... we could think of it as: for each possible number of reversals r, compute the min #moves. But that's expensive.

Alternatively, parametric: define D_t[v] = min cost. Since X fixed, just Dijkstra.

Hmm, here's another idea that could give a BFS-based solution: Note that reversals only matter via the count. Consider the "distance" as a pair (b, a) with lexicographic-ish ordering by a + bX. We could do a Dijkstra where the priority is a pair but... Since X can be arbitrary, no.

But here's a thought: maybe we can do the following: iterate over the number of reversals used, r = 0, 1, 2, ..., and compute the minimum path length with at most r reversals, until the marginal improvement can't beat... The total answer ≤ (some bound). Hmm, the number of reversals in the optimum can be up to N-1 (sample 3 style). And each round would be a multi-source BFS O(N+M) → O(N(N+M)) worst case → too slow.

OK, Dijkstra with scipy is the plan.

Actually, wait. Let me reconsider — there might be a neat trick to reduce to two BFS computations. Let's think about the parity structure: Since the path alternates orientation, and each reversal costs X... 

Think of it as: total cost = a + bX. Consider the "effective" cost per step in the alternating scenario. Hmm.

Alternatively, think of building the graph where nodes are (v, orientation) but noting that we can "compress": Since from (v,F) we either move (F) or reverse (X). Consider the "level" = number of reversals so far. Within a level, BFS. The levels form a chain: level k → level k+1 via reversal at any vertex. And min cost to level k vertex v = (min moves) + k*X... but not exactly: min cost at level k = moves_k(v) + k*X where moves_k(v) = min number of moves to reach v with exactly... hmm, with exactly k reversals? Then we'd need to know for each k. The set of Pareto-optimal (k, moves) pairs per vertex could be large.

Fine, Dijkstra.

Let me now think again about whether we even need the full Dijkstra — maybe we can restrict to a smarter formulation: 

Since a + bX, and each reversal must be "useful"... Let's think: consider the sequence of states visited: s_0=F, s_1, ..., s_k (orientations before each move). The number of reversals = number of index i in 0..k where s_i ≠ s_{i-1}... wait I need to define: reversals needed before move i is determined by required orientation. Let me define the sequence of orientations o_1, ..., o_k for the k moves, where o_i is the orientation in which move i is performed (must match: if move i goes forward along an original edge then o_i = F, else o_i = R). Number of reversals = #{i ∈ [1,k] : o_i ≠ o_{i-1}} where o_0 = F. So reversals = number of alternations in the sequence (F, o_1, ..., o_k).

So cost = k + X * alt(F, o_1..o_k). Right, and this is what the state graph computes.

OK let's finalize the code. I'll write it with scipy attempt inside try/except and pure-Python fallback.

One more thought on correctness of dedupe with numpy: `np.unique(u*N + v)` where u, v are 0-indexed in [0, N-1]. Good.

Also: what if M tokens are fewer than 2M due to input weirdness? Assume well-formed.

Let me write the final code.

```python
import sys
from heapq import heappush, heappop


def solve_py(N, M, X, us, vs):
    startf = [0] * (N + 2)
    startr = [0] * (N + 2)
    for i in range(M):
        startf[us[i]] += 1
        startr[vs[i]] += 1
    # prefix sums: startf[v] .. startf[v+1]
    s = 0
    for i in range(N + 1):
        c = startf[i]
        startf[i] = s
        s += c
    startf[N + 1] = s
    s = 0
    for i in range(N + 1):
        c = startr[i]
        startr[i] = s
        s += c
    startr[N + 1] = s
    ...
```
Hmm, this shifts: startf[i] originally = count of vertex i. After: startf[i] = sum of counts of vertices < i = start index. startf[N+1] = total. But I need startf[v+1] to be the end index of vertex v; startf[N+1] = total M. Yes, and for v ≤ N-1, startf[v+1] correctly computed as prefix. But careful: the loop sets startf[i] for i in 0..N, then startf[N+1] = s. Good. But then the working copy `pf = startf[:]` gives the start indices. Then for each edge: p = pf[a]; tof[p] = b; pf[a] = p+1. Good.

Let me just use itertools.accumulate for speed, or keep simple loops (N = 2e5 loops, fine).

Now writing the final solution.

```python
import sys
from heapq import heappush, heappop


def solve_scipy(N, M, X, us, vs):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    u = np.array(us, dtype=np.int64)
    v = np.array(vs, dtype=np.int64)
    key = np.unique(u * N + v)
    u = key // N
    v = key - u * N
    m = int(key.size)
    NN = 2 * N
    idx = np.arange(N, dtype=np.int64)
    rows = np.concatenate((u, N + v, idx, N + idx))
    cols = np.concatenate((v, N + u, N + idx, idx))
    dat = np.concatenate((np.ones(m), np.ones(m),
                          np.full(N, float(X)), np.full(N, float(X))))
    g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
    d = dijkstra(g, directed=True, indices=0)
    r1 = d[N - 1]
    r2 = d[NN - 1]
    return int(min(r1, r2))
```

Careful: np.ones(m) is float64 by default. Good. If m == 0? M ≥ 1 so m ≥ 1.

Note: `d` is a numpy array of float64; `min(r1, r2)` returns numpy float; int() works.

Now the main:

```python
def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    it = data[3:3 + 2*M]
    us = [0]*M
    vs = [0]*M
    # parse
    tmp = list(map(int, it))
    us = tmp[0::2]
    vs = tmp[1::2]
    us = [x-1 for x in us]
    vs = [x-1 for x in vs]
    ans = None
    try:
        ans = solve_scipy(N, M, X, us, vs)
    except Exception:
        ans = None
    if ans is None:
        ans = solve_py(N, M, X, us, vs)
    print(ans)
```

Wait, there's a risk: what if scipy raises an exception mid-way due to something else and we fall back — fine.

Hmm, one concern: if scipy's dijkstra fails silently giving inf → int(inf) raises OverflowError → caught by except → fallback. Good, since the exception happens inside solve_scipy.

Actually `int(np.inf)` raises OverflowError: "cannot convert float infinity to integer". Caught. Good.

Let me also double check the scipy node indexing: F-states: 0..N-1 for vertices 0..N-1. R-states: N..2N-1 where vertex x → N+x. 
- F-move for edge (u,v): u → v. rows u, cols v. ✓
- R-move for edge (u,v): from vertex v in R we move to u: rows N+v, cols N+u. ✓
- Reversal: (x, F) → (N+x, R)? Wait: rows idx = x, cols N + idx = N+x, weight X. ✓ and rows N+idx, cols idx weight X. ✓

Target: vertex N-1: F-state index N-1, R-state index N + (N-1) = 2N-1 = NN-1. ✓

Start: node 0 = (vertex 0, F). ✓

Now let me finalize and also think about whether `dijkstra` with `indices=0` and `directed=True` is correct API. Yes: `scipy.sparse.csgraph.dijkstra(csgraph, directed=True, indices=None, return_predecessors=False, unweighted=False, limit=np.inf, min_only=False)`. In scipy >= 1.?, `limit` param. Fine.

Hmm, one thing: in newer scipy versions, `csgraph` must be csr/csc; csr_matrix is fine.

Let me write the complete final code.

Also, minor: for the pure-Python fallback, I should handle the case where us/vs lists are large — fine.

Let me write out the pure python Dijkstra once more with attention to speed:

```python
def solve_py(N, M, X, us, vs):
    INF = float('inf')
    # CSR forward
    cnt = [0] * (N + 2)
    for a in us:
        cnt[a + 1] += 1
    for i in range(1, N + 2):
        cnt[i] += cnt[i - 1]
    startf = cnt
    tof = [0] * M
    pos = startf[:]  # note pos[a] = start index for a
    for i in range(M):
        a = us[i]
        p = pos[a]
        tof[p] = vs[i]
        pos[a] = p + 1
    cnt2 = [0] * (N + 2)
    for b in vs:
        cnt2[b + 1] += 1
    for i in range(1, N + 2):
        cnt2[i] += cnt2[i - 1]
    startr = cnt2
    tor = [0] * M
    pos = startr[:]
    for i in range(M):
        b = vs[i]
        p = pos[b]
        tor[p] = us[i]
        pos[b] = p + 1
    ...
```
Careful: cnt[a+1] += 1 then prefix → cnt[v] = start index of v. And startf[v+1] = end. Yes because cnt[v+1] after prefix = sum of counts for vertices ≤ v = end of v's block. ✓

Then Dijkstra loop as before.

I think we're good. Let me write the final answer.

Actually, one more thought about a potential subtle issue with the model: The problem says "Reverse the direction of all edges" — this flips all edges. And "Move along a directed edge from your current vertex" — in the current graph. Yes, that's what we modeled.

Also, is it possible to reach N and stop — yes, we stop when we reach vertex N. Our Dijkstra finds min dist to any state with vertex N-1.

Final code:

```python
import sys
from heapq import heappush, heappop


def solve_scipy(N, M, X, us, vs):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra

    u = np.array(us, dtype=np.int64)
    v = np.array(vs, dtype=np.int64)
    key = np.unique(u * N + v)
    u = key // N
    v = key - u * N
    m = int(key.size)
    NN = 2 * N
    idx = np.arange(N, dtype=np.int64)
    rows = np.concatenate((u, N + v, idx, N + idx))
    cols = np.concatenate((v, N + u, N + idx, idx))
    dat = np.concatenate((np.ones(m, dtype=np.float64),
                          np.ones(m, dtype=np.float64),
                          np.full(N, float(X), dtype=np.float64),
                          np.full(N, float(X), dtype=np.float64)))
    g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
    d = dijkstra(g, directed=True, indices=0)
    a = d[N - 1]
    b = d[NN - 1]
    return int(min(float(a), float(b)))


def solve_py(N, M, X, us, vs):
    INF = float('inf')
    startf = [0] * (N + 2)
    for a in us:
        startf[a + 1] += 1
    for i in range(1, N + 2):
        startf[i] += startf[i - 1]
    tof = [0] * M
    pos = startf[:]
    for i in range(M):
        a = us[i]
        p = pos[a]
        tof[p] = vs[i]
        pos[a] = p + 1

    startr = [0] * (N + 2)
    for b in vs:
        startr[b + 1] += 1
    for i in range(1, N + 2):
        startr[i] += startr[i - 1]
    tor = [0] * M
    pos = startr[:]
    for i in range(M):
        b = vs[i]
        p = pos[b]
        tor[p] = us[i]
        pos[b] = p + 1

    dist = [INF] * (2 * N)
    dist[0] = 0
    heap = [(0, 0)]
    target = N - 1
    hp = heappop
    hs = heappush
    while heap:
        c, s = hp(heap)
        if c > dist[s]:
            continue
        v = s >> 1
        if v == target:
            return c
        if s & 1:
            for i in range(startr[v], startr[v + 1]):
                ns = (tor[i] << 1) | 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    hs(heap, (nc, ns))
            ns = s ^ 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                hs(heap, (nc, ns))
        else:
            for i in range(startf[v], startf[v + 1]):
                ns = tof[i] << 1
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    hs(heap, (nc, ns))
            ns = s | 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                hs(heap, (nc, ns))
    r = dist[2 * (N - 1)]
    r2 = dist[2 * (N - 1) + 1]
    return min(r, r2)


def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    tmp = list(map(int, data[3:3 + 2 * M]))
    us = [x - 1 for x in tmp[0::2]]
    vs = [x - 1 for x in tmp[1::2]]
    ans = None
    try:
        ans = solve_scipy(N, M, X, us, vs)
    except Exception:
        ans = None
    if ans is None:
        ans = solve_py(N, M, X, us, vs)
    sys.stdout.write(str(ans))


main()
```

Wait: there's a subtle issue with the `dist[ns]` comparison when dist is INF (float) and nc is int: fine.

Also in solve_py, the returned `c` is int. Fine.

One more check on the scipy path: if there are self-loop edges (u==u) then rows/cols include (u,u) and (N+u,N+u) — csr with explicit self-loop entries, dijkstra handles fine.

Also: what if some vertex has an explicit 0 in csr? Not possible.

Potential issue: what if the graph is such that vertex N-1 in F is unreachable and R is unreachable? Problem guarantees reachable.

I think we're done. Let me double-check the `min(float(a), float(b))` if either is inf → min is the finite one → int fine. If both inf → OverflowError caught → fallback (which would then... return min(inf,inf) = inf → printed as "inf"). But guaranteed not to happen.

Let me reconsider one more time whether the state graph correctly models "reverse direction of all edges" including the possibility of reversing when at N — irrelevant.

Also consider: could it ever help to reverse the graph without moving and end at N? Only if we're already at N.

Final answer.

Actually, let me reconsider performance of the fallback more. Let me add one micro-optimization: local variable references for lists. Eh, it's fine.

Hmm, one more idea to make the fallback faster and simpler: precompute adjacency as list of lists? For 4e5 states, building list-of-lists with 8e5 entries is memory-heavy but ok. Using CSR slices is faster: `for ns in tof[startf[v]:startf[v+1]]:` — slicing creates a list but iterating over the slice may be faster than range+index. Let's use that:

```python
            for w in tof[sf:sf2]:
                ns = w + w
                ...
```
Hmm, `ns = tof[i] << 1` = 2*tof[i]. Using slice: `for w in tof[startf[v]:startf[v+1]]:` then `ns = w | w`? For non-negative ints, w<<1 = w+w. Let's use w*2 or w+w. Using precomputed doubled arrays! Better idea: store tof already doubled (2*head) and tor as 2*head+1. Then the inner loop is simpler:

```python
    tof2 = [x*2 for x in tof]  # or build directly
```
Building with list comprehension over 2e5 elements: fast.

So:
```python
    tof = [w + w for w in ...]
```
Let me build tof with the doubled values directly: when filling, `tof[p] = vs[i] + vs[i]`. And tor: `tor[p] = us[i] + us[i] + 1`.

Then inner loops:
```python
            for ns in tof[startf[v]:startf[v+1]]:
                nc = c + 1
                if nc < dist[ns]:
                    dist[ns] = nc
                    hs(heap, (nc, ns))
```
And for R: `for ns in tor[startr[v]:startr[v+1]]:` same.

That's cleaner and faster. Good.

Let me finalize with this.

Final code:

```python
import sys
from heapq import heappush, heappop


def solve_scipy(N, M, X, us, vs):
    ...

def solve_py(N, M, X, us, vs):
    INF = float('inf')
    startf = [0] * (N + 2)
    for a in us:
        startf[a + 1] += 1
    for i in range(1, N + 2):
        startf[i] += startf[i - 1]
    tof = [0] * M
    pos = startf[:]
    for i in range(M):
        a = us[i]
        p = pos[a]
        b = vs[i]
        tof[p] = b + b
        pos[a] = p + 1

    startr = [0] * (N + 2)
    for b in vs:
        startr[b + 1] += 1
    for i in range(1, N + 2):
        startr[i] += startr[i - 1]
    tor = [0] * M
    pos = startr[:]
    for i in range(M):
        b = vs[i]
        p = pos[b]
        a = us[i]
        tor[p] = a + a + 1
        pos[b] = p + 1

    dist = [INF] * (2 * N)
    dist[0] = 0
    heap = [(0, 0)]
    target = N - 1
    while heap:
        c, s = heappop(heap)
        if c > dist[s]:
            continue
        if (s >> 1) == target:
            return c
        nc = c + 1
        if s & 1:
            for ns in tor[startr[s >> 1]:startr[(s >> 1) + 1]]:
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush(heap, (nc, ns))
            ns = s ^ 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush(heap, (nc, ns))
        else:
            v = s >> 1
            for ns in tof[startf[v]:startf[v + 1]]:
                if nc < dist[ns]:
                    dist[ns] = nc
                    heappush(heap, (nc, ns))
            ns = s | 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                heappush(heap, (nc, ns))
    return min(dist[2 * target], dist[2 * target + 1])
```

Careful with the `nc` variable reuse in the R branch: I set `nc = c + X` after using nc = c+1 in the loop; that's fine order-wise. But in the R branch I compute `ns = s ^ 1` — s is odd so s^1 = s-1. ✓. And in F branch `ns = s | 1` = s+1 ✓.

Looks good. Write the final answer.
</thinking>

Looking at this problem, the key insight is that the whole graph's orientation is a global state. So the state is `(current vertex, current orientation)`, with:
- moving along an edge of the current orientation → cost 1
- flipping the whole orientation → cost X

Then the answer is the shortest distance from `(1, original)` to any state whose vertex is `N`.

Verification with sample 3: the path `1→2→3→4→5→6→7→8` needs a flip before *every* move (each single original edge must be traversed backwards), so cost = `7·X + 7 = 4294967299` ✓. Sample 4 also checks out (reach vertex 18 in flipped orientation with cost 20, then step to 20 → 21).

Implementation: build the doubled graph (2N nodes: F-copies `0..N-1`, R-copies `N..2N-1`; for each edge `(u,v)`: `u→v` and `N+v→N+u` with weight 1, plus `x↔N+x` with weight X) and run Dijkstra. I use SciPy if available (fast), otherwise a pure-Python CSR Dijkstra with early exit when the target vertex is popped. Duplicate input edges are deduplicated in the SciPy path (because `coo→csr` sums duplicates, which could otherwise inflate weights).

```python
import sys
from heapq import heappush, heappop


def solve_scipy(N, M, X, us, vs):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    u = np.array(us, dtype=np.int64)
    v = np.array(vs, dtype=np.int64)
    key = np.unique(u * N + v)
    u = key // N
    v = key - u * N
    m = int(key.size)
    NN = 2 * N
    idx = np.arange(N, dtype=np.int64)
    rows = np.concatenate((u, N + v, idx, N + idx))
    cols = np.concatenate((v, N + u, N + idx, idx))
    dat = np.concatenate((np.ones(m, dtype=np.float64),
                          np.ones(m, dtype=np.float64),
                          np.full(N, float(X), dtype=np.float64),
                          np.full(N, float(X), dtype=np.float64)))
    g = csr_matrix((dat, (rows, cols)), shape=(NN, NN))
    d = dijkstra(g, directed=True, indices=0)
    a = float(d[N - 1]); b = float(d[NN - 1])
    return int(min(a, b))


def solve_py(N, M, X, us, vs):
    INF = float('inf')
    startf = [0] * (N + 2)
    for a in us:
        startf[a + 1] += 1
    for i in range(1, N + 2):
        startf[i] += startf[i - 1]
    tof = [0] * M
    pos = startf[:]
    for i in range(M):
        a = us[i]; b = vs[i]; p = pos[a]
        tof[p] = b + b
        pos[a] = p + 1

    startr = [0] * (N + 2)
    for b in vs:
        startr[b + 1] += 1
    for i in range(1, N + 2):
        startr[i] += startr[i - 1]
    tor = [0] * M
    pos = startr[:]
    for i in range(M):
        b = vs[i]; a = us[i]; p = pos[b]
        tor[p] = a + a + 1
        pos[b] = p + 1

    dist = [INF] * (2 * N)
    dist[0] = 0
    heap = [(0, 0)]
    target = N - 1
    hp = heappop; hs = heappush
    while heap:
        c, s = hp(heap)
        if c > dist[s]:
            continue
        v = s >> 1
        if v == target:
            return c
        nc = c + 1
        if s & 1:
            for ns in tor[startr[v]:startr[v + 1]]:
                if nc < dist[ns]:
                    dist[ns] = nc
                    hs(heap, (nc, ns))
            ns = s ^ 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                hs(heap, (nc, ns))
        else:
            for ns in tof[startf[v]:startf[v + 1]]:
                if nc < dist[ns]:
                    dist[ns] = nc
                    hs(heap, (nc, ns))
            ns = s | 1
            nc = c + X
            if nc < dist[ns]:
                dist[ns] = nc
                hs(heap, (nc, ns))
    r1 = dist[2 * target]; r2 = dist[2 * target + 1]
    return min(r1, r2)


def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1]); X = int(data[2])
    tmp = list(map(int, data[3:3 + 2 * M]))
    us = [x - 1 for x in tmp[0::2]]
    vs = [x - 1 for x in tmp[1::2]]
    ans = None
    try:
        ans = solve_scipy(N, M, X, us, vs)
    except Exception:
        ans = None
    if ans is None:
        ans = solve_py(N, M, X, us, vs)
    sys.stdout.write(str(ans))


main()
```