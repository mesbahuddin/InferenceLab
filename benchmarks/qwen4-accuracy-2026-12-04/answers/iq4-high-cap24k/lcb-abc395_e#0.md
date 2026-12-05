<thinking>
Classic problem: Dijkstra on graph with two states (direction). But naive is 2N states with 2M*2 edges... Actually standard approach: build graph with N nodes, edges: for each original edge u->v, cost 1 from u to v, and cost X+1 from v to u. Then answer is shortest path from 1 to N. Wait — is that correct? Reversing edges twice costs 2X, which is worse than... Hmm, not necessarily; but the standard solution for this AtCoder problem (ABC ... "Directed Graph"?) Let me think.

Actually this is AtCoder problem "AGC 048 ..."? Let me recall: It's AtCoder Beginner Contest ... "Reverse and Leaping"? Hmm. Let me think about the actual model.

State: current vertex and current orientation of the whole graph. But the key insight: the number of reversals... Let's think: if we reverse the direction of all edges, moving along reversed edges. Consider a path that uses reversals: the sequence of reversals partitions the walk into segments where each segment moves along either original edges or reversed edges. Cost = number of moves + X * (number of reversals).

Claim: an optimal solution has at most... Hmm, could you ever need more than 1 reversal? Yes! Example: graph where you need original edges from 1 to a, then reversed edges from a to b (i.e., edge b->a), then original edges from b to N. Then you need 2 reversals. So the simple model with edges (u->v cost 1, v->u cost X+1) is wrong? Wait no—with that model, going from v to u costs X+1 which represents reversal plus one move; but with two reversals you'd pay 2X plus moves. Hmm, in that model, a path in the "mixed" graph corresponds to a walk where each segment either uses original edges (consecutive cost-1 edges) or a single reversed edge. That's not enough.

Hmm, but actually with the model: a walk in the mixed graph that alternates could correspond to... Let me think again. Actually the correct model: build a graph with 2N nodes: (v, 0) and (v, 1) meaning at vertex v with orientation 0 (original) or 1 (reversed). Edges: (v,0)->(u,0) cost 1 for each original edge v->u; (u,1)->(v,1) cost 1 for each original edge v->u; (v,0)->(v,1) cost X and (v,1)->(v,0) cost X. Then Dijkstra on 2N nodes with 2M + 2N edges. That's 4*10^5 nodes and ~8*10^5 edges. Feasible in Python with heapq, but need efficiency.

Wait, is this correct? Yes. The state (vertex, orientation) fully determines the moves. Reversal costs X regardless of orientation change. Yes this is exactly right.

But is 2N-state Dijkstra the intended solution? The constraints N, M up to 2e5. Dijkstra with heapq in Python with 8e5 edges — should be OK-ish (maybe a few seconds). Let's write it efficiently.

Alternative known trick: Since reversal twice = 2X which is ≥ X... but not directly useful.

Hmm, actually there's a known simpler solution: The answer = min over k of ... Actually, I recall this is AtCoder ABC 231 F? No... Let me recall: "ARC 116 ...". Hmm. Actually I think it's AtCoder problem "ABC 217 H"? Let me just do the 2N Dijkstra.

Actually, there's a subtlety: maybe there's a cleverer approach because doing Dijkstra on 2N states is fine. Let's just implement.

Implementation with adjacency in flat arrays (CSR) for speed:

Read input fast with sys.stdin.buffer.read().split().

Build CSR for forward edges: for each edge (u,v): forward: node id u (state 0) -> v (state 0), cost 1. Backward: node id N+v (state 1) -> N+u (state 1), cost 1. Plus reversal edges: for each vertex v: id v <-> id N+v, cost X.

Total nodes: 2N. Edges: 2M + 2N.

Implement Dijkstra with heapq, dist array of size 2N, using ints.

To speed up: use adjacency arrays built via sorting or counting. Let's build with lists:

heads via counting sort: 
- deg array size 2N.
- For each edge, increment deg[u] and deg[N+v].
- prefix sums, fill arrays to and cost. But we can avoid cost array since all move edges cost 1 and reversal edges cost X. Hmm, we need separate handling. Let's just include costs as a separate array of same length, or handle reversal edges implicitly: when popping node v with state s, we can also relax node with opposite state at cost X. That saves 2N edges.

So adjacency contains only 2M edges (each directed): for edge (u,v): from state-0 copy of u to state-0 copy of v (cost 1); from state-1 copy of v to state-1 copy of u (cost 1).

Then Dijkstra: pop (d, node). If node >= N: it's state 1 for vertex node-N+1... Let's define node index: state 0 vertex v (1-indexed) -> v-1; state 1 vertex v -> N + v - 1.

When we pop node with distance d, we compute d2 = d + X and try to relax the mirrored node: mirror = node ^ (N if ...). Hmm, with node in [0, N-1] for state 0 and [N, 2N-1] for state 1, mirror = node + N if node < N else node - N.

So: relax mirror with d+X, then relax neighbors with d+1.

Careful with X possibly huge (1e9) and path lengths — dist can be up to about N * something; fine with Python ints.

Also early exit when popping node index N-1 (state 0, vertex N) or 2N-1 (state 1, vertex N). Actually we need minimum over both; since Dijkstra pops in increasing order, the first time we pop either of those two nodes, that's the answer. Wait, but is it correct? The target is "reach vertex N", regardless of orientation. So yes, the first pop among those two nodes gives the min distance. But careful: distance to (N, state) — we pop in order, so the first popped one of the two is minimal. Yes.

Let me verify sample 3: N=8, answer 4294967299. That's just big.

Let me write the code:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    us = [0]*m; vs = [0]*m
    # parse
    deg = [0]*(2*n)
    ptr = 3
    tmp_u = [0]*m
    tmp_v = [0]*m
    for i in range(m):
        u = int(data[ptr]); v = int(data[ptr+1]); ptr += 2
        tmp_u[i] = u-1; tmp_v[i] = v-1
        deg[u-1] += 1        # state0: u -> v
        deg[n + v - 1] += 1  # state1: v -> u
    # prefix sums
    start = [0]*(2*n+1)
    s = 0
    for i in range(2*n):
        start[i] = s
        s += deg[i]
    start[2*n] = s
    pos = start[:]  # copy of size 2n+1
    to = [0]*(2*m)
    for i in range(m):
        u = tmp_u[i]; v = tmp_v[i]
        to[pos[u]] = v
        pos[u] += 1
        p = n + v
        to[pos[p]] = n + u
        pos[p] += 1
    INF = float('inf')
    dist = [INF]*(2*n)
    dist[0] = 0
    heap = [(0, 0)]
    target0 = n-1
    target1 = 2*n-1
    while heap:
        d, node = heappop(heap)
        if d > dist[node]:
            continue
        if node == target0 or node == target1:
            print(d)
            return
        # reversal
        m2 = node + n if node < n else node - n
        nd = d + x
        if nd < dist[m2]:
            dist[m2] = nd
            heappush(heap, (nd, m2))
        nd1 = d + 1
        for k in range(start[node], start[node+1]):
            w = to[k]
            if nd1 < dist[w]:
                dist[w] = nd1
                heappush(heap, (nd1, w))
    # unreachable shouldn't happen
main()
```

Wait, note start[node+1] works because start is prefix sums with start[2n] = total. But careful: I computed start[i] = s before adding deg[i], so start[i] is the beginning index and start[i+1] = start[i]+deg[i]. Yes, but only for i up to 2n-1, and start[2n] = s after the loop = total. Good.

Potential performance: 2e5 nodes*2 = 4e5 nodes, edges 4e5. Heap operations up to ~ 4e5 pushes of move edges plus 4e5 reversals. Should be OK, maybe ~2-4 seconds in Python. Let's optimize a bit.

Optimization ideas:
- Use local variable references for heappush/heappop, dist, to, start.
- Avoid function call overhead by inlining loops.
- Use a faster parsing: map(int, data).

Alternative: since edge weights are 1 and X, we could use dial's algorithm / bucket queue, but X can be huge. However distances: each move costs 1, reversal costs X. Hmm, we could use a different approach: 0-1-like BFS? Not directly.

Actually, note that the graph is essentially: dist = min over j of (min moves...). Hmm.

Alternatively, we can think: cost = number of moves + X * number of reversals. Since reversals of the whole graph... Actually, a cleaner formulation: it's Dijkstra on the product graph. Let's just implement Dijkstra efficiently.

Another optimization: instead of pushing reversal edges into the adjacency, handle inline as I did. Good.

Micro-optimizations: use array module? Lists are fine.

Let's also consider: parsing with list comprehension over ints: `it = list(map(int, data))` for 4e5+3 numbers — fine.

Let me restructure parsing to build degrees quickly:

```python
data = sys.stdin.buffer.read().split()
n = int(data[0]); m = int(data[1]); x = int(data[2])
# flatten edges
arr = list(map(int, data[3:3+2*m]))
```
Then us = arr[0::2], vs = arr[1::2].

Compute degrees: 
```python
deg = [0]*(2*n)
for u in us: deg[u-1] += 1
for v in vs: deg[v-1] += 1  # since state1 target base is n + v -1, and offset within is v-1... 
```
Hmm, careful with index mapping: state-1 node for vertex w is n + w - 1 = (n-1) + w. Let me define offset OFF = n. Node for state1 vertex w = n + w - 1... Let's just use 0-indexed vertices: vertex v in 0..n-1. State 0 node = v, state 1 node = n + v. Then edge u->v (0-indexed) gives state0 edge u->v, state1 edge (n+v)->(n+u).

Then degrees: for state0: deg[u]+=1; for state1: deg[n+v] += 1. Using lists: deg[u]+=1 for all u in us, deg[v+n]+=1 for v in vs.

We could speed up with collections or by using a loop. m=2e5, loops fine.

Let's write:

```python
deg = [0]*(2*n)
for u in arr[0::2]:
    deg[u-1] += 1
for v in arr[1::2]:
    deg[v-1+n] += 1
```

Then prefix sums: start = list(accumulate(deg)) with a 0 prepended. Using itertools.accumulate.

Then fill:
```python
pos = start[:-1]  # careful need mutable copy
to = [0]*(2*m)
us = arr[0::2]; vs = arr[1::2]
for i in range(m):
    u = us[i]-1; w = vs[i]-1
    ...
```
Better: iterate over pairs via zip(us, vs).

Actually a neat trick to build CSR without an inner Python loop over m: use sorting. But loop is fine.

Alternative faster approach for building CSR: We can sort edge indices. Hmm, a common trick:

```python
order = sorted(range(2*m), key=...)
```
That's slower. Just do the loop.

Let me write final code:

```python
import sys
from heapq import heappush, heappop
from itertools import accumulate

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    arr = data[3:3+2*m]
    us = list(map(int, arr[0::2]))
    vs = list(map(int, arr[1::2]))
    # 0-indexed
    us = [u-1 for u in us]
    vs = [v-1 for v in vs]
    nn = 2*n
    deg = [0]*nn
    for u in us:
        deg[u] += 1
    for v in vs:
        deg[v+n] += 1
    start = [0] + list(accumulate(deg))
    pos = start[:]  # length nn+1
    to = [0]*(2*m)
    for i in range(m):
        u = us[i]; w = vs[i]
        p = pos[u]
        to[p] = w
        pos[u] = p+1
        q = pos[w+n]
        to[q] = n+u
        pos[w+n] = q+1
    INF = float('inf')
    dist = [INF]*nn
    dist[0] = 0
    heap = [0]  # encode d*nn + node? 
    ...
```

Encoding heap items as single integers: d * nn + node — this makes comparisons fast and heap operations cheaper (single int comparisons instead of tuples). Max distance: bounded by something like 2e5 * (X+1)? dist could be up to ~ N * X ≈ 2e5 * 1e9 = 2e14, times nn=4e5 → 8e19, still fine for Python ints (but slower for big ints? Python handles arbitrary ints; numbers > 2^63 require multi-digit but comparisons still fast). Alternatively use tuples (d, node) — tuples compare fine. Single int encoding is typically faster. Let's use encoding with a shift: (d << 19) | node, since nn ≤ 4e5 < 2^19 = 524288. Then node = item & (nn-1)? Not exactly since nn may not be power of 2. Use mask = 2^19 - 1 = 524287, node = item & mask; d = item >> 19. That works since node < nn ≤ 524288... wait nn = 2*2e5 = 4e5 < 524288. Good.

d max: what's the max distance? Worst case: path with many reversals? Each reversal costs X=1e9, and number of reversals in an optimal path ≤ ... could be up to N-1? Then d ≤ 2e5 * 1e9 = 2e14, shifted left by 19 → 2e14 * 5e5 = 1e20. Python handles it but arithmetic slightly slower. Fine.

Actually let's think about whether more than 1 reversal ever needed — yes as argued. So dist can be large.

Let's also do lazy deletion: check if d > dist[node] → skip.

Alternatively, we can do a proper Dijkstra without pushing duplicates by checking at pop. Standard lazy Dijkstra is fine.

Early termination: if node == n-1 or node == 2n-1, print d and return.

Let me double-check sample 2: N=5, edges: 1->2,2->4,3->1,3->5,4->3,5->2, X=1. 0-indexed: 0->1,1->3,2->0,2->4,3->2,4->1.
Dijkstra from state0 node 0: d=0. Neighbors: node1 (state0 of vertex 2) d=1. Also mirror node n+0 = 5 with d=1.
Pop node1 (d=1): neighbor state0 of vertex 4 = node 3, d=2. Mirror node 3+5=8, d=2.
Pop mirror 5 (d=1): state1 edges: for edge u->v: (n+v)->(n+u). Edges into vertex 1 (index 0): edge 3->1, so (n+2)->(n+0) = 7->5. Not from 5. Edge... from state1 node 5 = state1 vertex 1: need edges v->1 in original where... wait state1 node n+w has outgoing edges to n+u for edges u->w. Vertex 1 (index 0) has incoming edges from vertex 3 (index 2): edge 3->1 → (n+2)->(n+0)=7->5. So node 5 has no outgoing state1 edges. Hmm, that's right: reversed graph: edges reversed: 2->1, 4->2, 1->3, 5->3, 3->4, 2->5. From vertex 1 in reversed graph: 1->3. In state1 node terms: from n+0 to n+2. Let me recheck: reversed edge of u->v is v->u, cost 1. So state1 edge: node (n+v) -> node (n+u). For edge u=2(index),v=0: gives n+0 -> n+2. So my building: for edge with source u and target w: state1 edge from n+w to n+u. Yes I did `to[pos[w+n]] = n+u`. Correct. So node 5 (=n+0) → n+2 = 7, cost 1, so d=2. Good, matches sample: 1→2 (cost1), reverse (cost1), 2→5 (cost1), 5→3 (cost1)... total path to 5: 1→2 (1), reverse (1), move 2→5 (1) = 3. 

In my Dijkstra: pop node1 d=1: mirror node 6 (=n+1, state1 vertex2) d=2. Then pop node 6 d=2: state1 edges from n+1: edges with target 1 (index 1): edge 5->2 (u=4,v=1): n+1 -> n+4. And also mirror node 1 with d=3. Then state1 edge gives n+4 = state1 vertex 5, with d=3. Also target node 2n-1 = 9 = n+4. When popped with d=3 → answer 3. But we also pop node 4 (state0 vertex5) at d=? state0 edges to vertex 5 (index 4): from vertex 3 (index 2): 3->5. dist to state0 node 3: from 0→1→3 at d=2, so node 3 d=2, then node 4 = 3. So node 4 popped at 3 too. Either gives 3. Correct.

Now performance concerns. Let's write the Dijkstra loop tightly:

```python
    MASK = (1 << 19) - 1
    dist = [INF]*nn
    dist[0] = 0
    heap = [0]
    push = heappush; pop = heappop
    t0 = n-1; t1 = 2*n-1
    while heap:
        item = pop(heap)
        d = item >> 19
        node = item & MASK
        if d > dist[node]:
            continue
        if node == t0 or node == t1:
            sys.stdout.write(str(d))
            return
        # reversal
        mnode = node + n if node < n else node - n
        nd = d + x
        if nd < dist[mnode]:
            dist[mnode] = nd
            push(heap, (nd << 19) | mnode)
        nd = (d+1) << 19
        for k in range(start[node], start[node+1]):
            w = to[k]
            if nd < dist[w]:
                dist[w] = nd >> 19  # hmm messy
                push(heap, nd | w)
```

Simplify: precompute d1 = d+1; then key = d1 << 19; and dist[w] = d1.

```python
        d1 = d + 1
        key1 = d1 << 19
        for k in range(start[node], start[node+1]):
            w = to[k]
            if key1 < dist[w]... 
```
Comparing dist values: store dist as raw distances (not shifted) to keep comparison consistent. Let's store dist[node] = d1 and compare with d1 < dist[w].

Inner loop:
```python
        for k in range(start[node], start[node+1]):
            w = to[k]
            if d1 < dist[w]:
                dist[w] = d1
                push(heap, key1 | w)
```

That's fine. Alternatively, use slices: `for w in to[start[node]:start[node+1]]:` — slicing creates a list but iteration is faster than range indexing. For 4e5 total edges, slicing overhead may be fine and faster. Let's use slices.

Total work: fine.

One more consideration: heap could get large but that's ok.

Let me also handle potential edge: n could equal... N≥2 so fine. Start node 0 (vertex 1, state 0). If n-1 == 0? No, n≥2.

Also, what if 1 and N... fine.

Edge case: reading input where M lines might have fewer tokens? Trust.

Let me finalize.

Also to speed parsing: `data = sys.stdin.buffer.read().split()`. Then arr = data[3:]; us = arr[0::2]; vs = arr[1::2]; then convert to ints: us = list(map(int, us)) etc. Then subtract 1: us = [u-1 for u in us].

Degrees: 
```python
deg = [0]*nn
for u in us: deg[u] += 1
for v in vs: deg[v] += 1
```
Wait: state0 source is u; state1 source is n+w where w is target. So deg[u] += 1 for each edge source, and deg[n+w] += 1 for each edge target. So:
```python
for u in us: deg[u]+=1
for w in vs: deg[n+w] += 1
```
Yes.

Build:
```python
pos = start[:]  # includes start[nn]; fine, pos[u] used for u < nn
for u, w in zip(us, vs):
    p = pos[u]; to[p] = w; pos[u] = p+1
    base = n + w
    q = pos[base]; to[q] = n + u; pos[base] = q+1
```

Good.

Final code:

```python
import sys
from heapq import heappush, heappop
from itertools import accumulate

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    arr = data[3:3+2*m]
    us = [int(t)-1 for t in arr[0::2]]
    vs = [int(t)-1 for t in arr[1::2]]
    nn = 2*n
    deg = [0]*nn
    for u in us:
        deg[u] += 1
    for v in vs:
        deg[n+v] += 1
    start = [0] + list(accumulate(deg))
    pos = start[:]
    to = [0]*(2*m)
    for u, v in zip(us, vs):
        p = pos[u]
        to[p] = v
        pos[u] = p+1
        b = n+v
        q = pos[b]
        to[q] = n+u
        pos[b] = q+1
    INF = float('inf')
    dist = [INF]*nn
    dist[0] = 0
    heap = [0]
    push = heappush; pop = heappop
    t0 = n-1
    t1 = nn-1
    out = sys.stdout.write
    while heap:
        item = pop(heap)
        node = item & 524287
        d = item >> 19
        if d > dist[node]:
            continue
        if node == t0 or node == t1:
            out(str(d) + "\n")
            return
        mn = node + n if node < n else node - n
        nd = d + x
        if nd < dist[mn]:
            dist[mn] = nd
            push(heap, (nd << 19) | mn)
        d1 = d + 1
        key = d1 << 19
        s = start[node]; e = start[node+1]
        if s != e:
            for w in to[s:e]:
                if d1 < dist[w]:
                    dist[w] = d1
                    push(heap, key | w)
    # shouldn't reach
main()
```

Hmm, one thing: MASK 524287 = 2^19-1, and node < nn ≤ 400000 < 524288 ✓.

Also, using float('inf') for dist comparisons with ints works.

Double-check sample 4 mentally? Hard; trust the model.

Let me verify sample 1: answer 4. Edges 0-indexed: 0->1,1->3,2->0,2->4,3->2,4->1, X=5. Target vertex 5 → index 4. Dijkstra: 0→1 (1), 1→3 (2), 3→2 (3), 2→4 (4). So answer 4 with pure forward. Reverse-based cheaper ones need X=5 which is ≥. Any shorter forward path? BFS: from 0: {1}, {3}, {2}, {4} → distance 4. Yes answer 4. ✓.

Sample 3: N=8, edges: 2->1,2->3,4->3,4->5,6->5,6->7,8->7, X=613566756. Start at 1, target 8. Forward: from 1 no outgoing. Reverse once: reversed edges: 1->2, 3->2, 3->4, 5->4, 5->6, 7->6, 7->8. From 1: 1->2 (cost1). Reversed again: original from 2: 2->1, 2->3. So 1->2 (1), rev (X), 2->3 (1), rev (2X), 3->4 (1) [reversed graph], rev (3X), 4->5 (1), rev(4X)... hmm. Answer 4294967299 = ? 613566756 * 7 = 4294967292, plus 7 = 4294967299. So 7 reversals + 7 moves. Let's check: 7X+7. Hmm interesting. Our model would find that.

Let me trace roughly: path 1 →(rev) 2 →(rev) 3 → ... Actually reversed graph from 1: 1->2. Then 2 in original: 2->1, 2->3. Hmm. Let's compute: The answer of 7 reversals and 7 moves suggests the graph structure (a tree-ish path). Our Dijkstra should handle it.

Let's trust.

One risk: performance. Let's estimate: 4e5 nodes, each popped once (plus duplicates). Number of pushes ≤ number of edge relaxations that improve ≤ maybe 2-3 * edges = ~1.2e6. Each heappush/heappop on ints ~1µs → ~2-3 s. Hmm, might be tight but probably acceptable. Could optimize with a different algorithm.

Alternative: Dial's algorithm with buckets? Distances are d (moves count) and X + stuff. Actually, we could use a monotonic structure: note that all edge weights are either 1 or X. This is like a "small weight integer" problem only if X is small. But here X is huge. However, note that distances form a structure: dist = k*X + r where r is small? Not exactly — dist values are sums of 1s and Xs, so dist = a*X + b with a = number of reversals, b = number of moves. The number of reversals a in an optimal path is at most... could be up to N. Hmm.

Alternatively use Dijkstra with a heap of tuples — ints encoding is better.

Another optimization: we could reduce work: note that the mirror edge relaxations are only 1 per pop, cheap.

Alternative approach for speed: use a two-level structure. Hmm, let's think about a smarter algorithm.

Observation: Let d(v) = dist in state 0 and e(v) = dist in state 1. Transitions:
d(v) = min(1 + min over edges u->v of d(u), e(v) + X)
e(v) = min(1 + min over edges u->v of e(u), d(v) + X)

This is Dijkstra on product graph. It's inherently a shortest path problem.

Alternatively: think of it as: total cost = number of moves + X * number of reversals. Define f(k) = minimum number of moves using at most k reversals? Hmm, that's a different formulation. Actually maybe: For each number of reversals k, define the "k-th layer graph" — too complex.

I think Dijkstra is intended: constraints N,M ≤ 2e5, and in C++ Dijkstra with 4e5 nodes is trivial. Python needs care but should be OK.

Let me optimize the implementation more:

- Use arrays via `array` module? List of Python ints is fine; array('q') might be slower for indexing (creates int objects). Lists are faster for random access. Keep lists.

- Instead of lazy-deletion Dijkstra with a heap, we could use the fact that many relaxations are to dist+1... Not simple.

I think it's fine. Let's also consider avoiding the heap for equal-key buckets: Since edge weights are 1 and X, we could use a Dial-like bucket queue with buckets indexed by distance modulo... no, distances can be huge.

Alternative: use "heap" but with lazy deletion which is what we have.

Actually here's a thought: We can reduce the graph. Note that in an optimal path, you never reverse twice in a row at the same vertex... irrelevant.

Let me also consider potential worst case: a path graph with N=2e5 where each reversal helps. Then the number of reversals ~ N, and the heap has many entries. Still fine.

I'll finalize. One more micro-opt: put everything inside main() (local variable access). Done.

Let me write the final answer.

Also handle possible trailing issues if data has extra whitespace — fine.

Final check on `arr = data[3:3+2*m]` — arr[0::2] gives sources, arr[1::2] gives targets. ✓

Output: print integer.

Let me write it.
</thinking>

## Analysis

The state of the system is fully described by:
- **which vertex you're at**
- **the current orientation of the whole graph** (original or reversed)

So we build a product graph with `2N` nodes:
- `(v, 0)` — at vertex `v`, original orientation
- `(v, 1)` — at vertex `v`, reversed orientation

Edges (weights):
- For each original edge `u → v`: `(u,0) → (v,0)` with cost `1`, and `(v,1) → (u,1)` with cost `1` (in the reversed graph that edge goes `v → u`).
- `(v,0) ↔ (v,1)` with cost `X` (the reversal operation).

Answer = shortest path from `(1,0)` to any node representing vertex `N` (either orientation). Since Dijkstra pops nodes in increasing distance order, the first time we pop either of those two target nodes, that distance is the answer.

Implementation notes for speed:
- CSR (flat arrays) adjacency built with counting/prefix sums.
- Heap entries encoded as a single integer `(dist << 19) | node` (since `2N ≤ 4·10^5 < 2^19`) — integer comparisons are much faster than tuple comparisons.
- Reversal edges are handled inline (one relaxation per pop) instead of stored in adjacency, saving `2N` stored edges.
- Lazy deletion: skip popped entries whose stored distance is stale.
- Early exit when a target node is popped.

```python
import sys
from heapq import heappush, heappop
from itertools import accumulate


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    arr = data[3:3 + 2 * m]
    us = [int(t) - 1 for t in arr[0::2]]
    vs = [int(t) - 1 for t in arr[1::2]]

    nn = 2 * n                      # node id: state0 vertex v -> v ; state1 -> n + v
    deg = [0] * nn
    for u in us:
        deg[u] += 1                # state0 edge u -> v
    for v in vs:
        deg[n + v] += 1            # state1 edge (n+v) -> (n+u)

    start = [0] + list(accumulate(deg))
    pos = start[:]
    to = [0] * (2 * m)
    for u, v in zip(us, vs):
        p = pos[u]
        to[p] = v
        pos[u] = p + 1
        b = n + v
        q = pos[b]
        to[q] = n + u
        pos[b] = q + 1

    INF = float('inf')
    dist = [INF] * nn
    dist[0] = 0
    heap = [0]                     # (0 << 19) | node0
    push = heappush
    pop = heappop
    t0 = n - 1                     # vertex N, state 0
    t1 = nn - 1                    # vertex N, state 1
    out = sys.stdout.write

    while heap:
        item = pop(heap)
        node = item & 524287
        d = item >> 19
        if d > dist[node]:
            continue
        if node == t0 or node == t1:
            out(str(d) + "\n")
            return

        # reversal edge
        if node < n:
            mn = node + n
        else:
            mn = node - n
        nd = d + x
        if nd < dist[mn]:
            dist[mn] = nd
            push(heap, (nd << 19) | mn)

        # move edges (cost 1)
        d1 = d + 1
        key = d1 << 19
        s = start[node]
        e = start[node + 1]
        if s != e:
            for w in to[s:e]:
                if d1 < dist[w]:
                    dist[w] = d1
                    push(heap, key | w)


main()
```