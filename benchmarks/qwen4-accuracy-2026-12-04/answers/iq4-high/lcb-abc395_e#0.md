<thinking>
Classic problem: AtCoder ABC 168 F ... wait, actually it's ABC "Reverse and Leaping"? Let me think.

The known solution: Note that reversing all edges twice costs 2X, useless. The key insight: reversing all edges is equivalent to... Actually a known solution: the answer equals shortest path where we consider that reversing edges means moving in reverse direction on some edges, but with parity constraint on the number of reversals. Actually the classic trick: Since reversing all edges globally, the cost of a path alternating forward/backward is: cost = number of moves + X * (number of reversals). Note that the state is (vertex, parity of reversals). But reversing edges affects whole graph, so the state is (vertex, direction parity) and edges: forward edge v->u costs 1 in state 0, backward edge (reverse of forward) costs 1 in state 1... Wait, careful.

Hmm, but reversing the direction of all edges globally: if in state 0 (original orientation), you traverse edge v->u forward. If you reverse (state 1), the edge becomes u->v, so you can traverse v->u only by going backwards from v? Wait no: after reversing, edge that was u->v becomes v->u. So the set of reversed edges: each original edge u->v can now be traversed as v->u.

So state = (vertex, parity). In parity 0, from v you can go to u if original edge v->u exists (cost 1). In parity 1, from v you can go to u if original edge u->v exists (cost 1). Transitions between parity: cost X.

So it's a Dijkstra on 2N nodes, 2M + 2N edges. That's fine: N, M up to 2e5, so 4e5 nodes, 4e5 edges plus 4e5 flip edges. Dijkstra in Python with heapq should be doable but might be slow. Hmm, but wait — is that the correct model? Let's check: is the state just parity? Yes, since reversing all edges twice returns to original. But careful: the actual reversal happens globally, and the number of reversals determines parity. Indeed the state is (vertex, number of reversals mod 2). But is it valid? When you reverse edges, you might have a partial path... yes, the state fully determines the graph orientation.

Hmm but actually wait. There's a subtlety: the problem statement says "if and only if there was a directed edge from v to u immediately before this operation, there is a directed edge from u to v immediately after this operation." So it's reversing all edges. Yes.

But the known problem is AtCoder ABC 168 F? No. Let me recall: This is "AGC 043 ..."? Actually I recall a problem: "Reverse and Leaping" no. Hmm, I recall an AtCoder problem where the answer involves the trick that reversing edges is equivalent to flipping all edges and the parity thing matters with X possibly less than 2... Hmm, actually I recall problem ABC 156 F? Let me just think about whether the 2-layer Dijkstra gives correct answers for the samples.

Sample 1: N=5, edges 1->2,2->4,3->1,3->5,4->3,5->2, X=5. Start vertex 1, target 5. Path 1->2->4->3->5 cost 4. In the 2-layer model: from (1,0) to (2,0) to (4,0) to (3,0) to (5,0): cost 4. Yes, answer 4. Good.

Sample 2: X=1: (1,0)->(2,0) cost1, flip to (2,1) cost 1, from (2,1) we need original edge 2->... hmm we need edge into... In parity 1, from v go to u if original u->v. From 2, we need original edge u->2: 5->2, so go to 5 cost 1. Total 3. Yes matches.

Sample 3: answer 4294967299 which is large, presumably X times something plus moves. Let's trust.

Sample 4: N=20, M=13, X=5, answer 21. Hmm, 13 edges... path with reversals. Let's trust the model.

Wait, but there's a subtlety: Is it truly the case that the minimum in the parity model equals the true answer? Consider that a solution might reverse edges more than needed, but that's captured. And the parity model exactly captures the process: at any time, the state is current vertex and the number of reversals so far mod 2 (since the graph orientation only depends on parity). Moves cost 1. Yes exact.

Hmm, but wait. Is there a subtlety I'm missing that makes this problem harder? Let me recall: I think this is AtCoder ABC "Reverse and Switch"? Let me search memory: "AGC 043 B"? Hmm. Actually I think this is from ABC 156 E? Let me think about "AtCoder Beginner Contest 168 problem ... " Hmm.

Actually I now recall a problem: ABC 208 or similar where reversing all edges with cost X and the trick is that you need to consider parity of reversals and the answer requires Dijkstra with 2N states. That seems plausible. But maybe there's a catch: the graph orientation after reversal — you can only reverse when... no restriction.

Hmm, one catch: could it be beneficial to reverse edges and the "parity" state to be combined... no.

Wait, actually, hold on. There's a subtlety! The reversal operation reverses ALL edges globally, but consider the following: the path uses edges in the current orientation. When you're at vertex v in orientation state s, moving along an edge in orientation state s corresponds to... yes, exactly as modeled. The state space is 2N. So Dijkstra works.

But hold on — this seems too easy for a problem where the answer may exceed 32-bit. Hmm, X up to 1e9 and up to 2e5 moves... 2e5 * 1e9 = 2e14, fits in Python ints. Fine.

Hmm, wait. But let me reconsider. I vaguely recall a problem where the trick was more subtle: the answer involves noticing that you never need more than... Hmm, let me reconsider the sample 3 to verify the model.

Sample 3: N=8, M=7, X=613566756. Edges: 2->1, 2->3, 4->3, 4->5, 6->5, 6->7, 8->7. Start 1, target 8. Answer 4294967299.

Let's compute in my model. We start at vertex 1, orientation forward. From 1, original edges out of 1: none (edges from 1: none). So we must flip (cost X). Now orientation backward: from v go to u if original u->v. From 1: original edges into 1: 2->1, so go to 2 (cost 1). Now in backward orientation from 2: need original edges into 2: none. Hmm. So from (2,1) no forward-backward moves; we can flip to (2,0): then from 2 we can go to 1 or 3. Or go back to 1.

Let's think: path 1 -> (flip) -> 2 -> (flip) -> 3? Let's compute: (1,0) -flip X-> (1,1) -move 1-> (2,1). Then from (2,1): moves need original edge into 2 — none. Flip: (2,0) cost X. Then from (2,0): move to 1 or 3. To 3 cost 1: (3,0). Then from (3,0): edges out of 3: none. Flip: (3,1). From (3,1): need original edge into 3: 2->3, 4->3. So go to 2 or 4. Go to 4 (cost 1): (4,1). From (4,1): edges into 4: none. Flip (4,0): move to 3 or 5. Move to 5: (5,0). From (5,0): edges out of 5: none. Flip (5,1): edges into 5: 4->5, 6->5. Go to 6: (6,1). From (6,1): edges into 6: none. Flip (6,0): move to 5 or 7: go to 7: (7,0). From (7,0): edges out of 7: none. Flip (7,1): edges into 7: 6->7, 8->7 → go to 8: cost 1. 

Count flips: let's count: flips at 1, 2, 3, 4, 5, 6, 7 = 7 flips? moves: 1->2, 2->3, 3->4, 4->5, 5->6, 6->7, 7->8 = 7 moves. Total = 7X + 7 = 7*613566756 + 7 = 4294967292 + 7 = 4294967299. Yes! Matches exactly. 

So the model is correct. Now implement efficient Dijkstra in Python for 4e5 nodes and up to ~1.2e6 edges. That could be slow in pure Python but let's optimize.

Alternative: since the state graph is 2 layers with weights 1 for intra-layer edges and X for cross edges, we could do a 0-1-ish BFS? Not exactly, weights 1 and X arbitrary. Could use a Dijkstra with heapq. With N=2e5, M=2e5: total edges = 2*M (intra) + 2*N (cross) = 4e5 + 4e5 = 8e5 edges. Dijkstra with heapq in Python: maybe ~2-3 seconds. Should be acceptable hopefully.

Let's think of a smarter approach to reduce work. Actually, we can note that parity-0 and parity-1 nodes... hmm.

Alternative approach: Instead of full Dijkstra on 2N nodes, note that the cost is (number of moves) + X*(number of flips). Hmm, there might be a nice structure but Dijkstra is simplest.

Let me think about an efficient implementation:

Build adjacency in CSR arrays using lists (avoid dict). Use arrays via `array` module or plain lists.

Implementation plan:
1. Read input fast with sys.stdin.buffer.read().split().
2. Build forward adjacency CSR: for each vertex, list of out-neighbors in original graph; and reverse adjacency CSR: for each vertex, list of in-neighbors (predecessors).
3. Dijkstra on states: state id = v for parity 0, v + N for parity 1 (0-indexed vertices).

Neighbors of (v, 0): forward neighbors (cost 1 each), plus (v,1) with cost X.
Neighbors of (v,1): backward neighbors (predecessors) (cost 1 each), plus (v,0) with cost X.

Dijkstra: use heapq with (dist, node). Push cross edges on the fly (don't store in adjacency).

Pseudo:

```python
import sys, heapq
def main():
    data = sys.stdin.buffer.read().split()
    idx=0
    n=int(data[0]); m=int(data[1]); x=int(data[2])
    # CSR build
    us = data[3::2]... 
```
Careful: data[3:], pairs u,v. Let's parse: `arr = list(map(int, data))` might be slow-ish for 4e5+3 numbers — fine (fast enough).

Build CSR:
```
deg = [0]*(n+1)
rdeg = [0]*(n+1)
u_list = [0]*m; v_list=[0]*m
for i in range(m):
    u = arr[3+2*i]; v = arr[4+2*i]
    u_list[i]=u; v_list[i]=v
    deg[u]+=1; rdeg[v]+=1
```
Loop over 2e5 in Python: fine.

Better: use slicing: `us = arr[3:3+2*m:2]`, `vs = arr[4:4+2*m:2]`. Then count degrees with a loop.

CSR:
```
start = [0]*(n+2)
for u in us: start[u+1]+=1
prefix sums
adj = [0]*m
pos = start[:]  # copy
for u,v in zip(us,vs):
    adj[pos[u]] = v; pos[u]+=1
```
Loops of 2e5 each — acceptable.

Then Dijkstra:

```
INF = float('inf')
dist = [INF]*(2*n+1)
dist[0] = 0  # vertex 1 -> index 0 (0-based vertex 0)
target = n  # vertex N in 0-based: n-1, so state ids n-1 and 2n-1
h = [(0,0)]
while h:
    d,u = heapq.heappop(h)
    if d > dist[u]: continue
    if u == n-1 or u == 2*n-1: print(d); return
    ...
```

Actually simpler: check when popping u == n-1 (parity 0) or 2n-1 (parity 1), print d and exit.

Inner loop:
```
if u < n:
    # parity 0: forward neighbors
    v0 = u  # 0-based
    for k in range(start[v0], start[v0+1]):
        w = adj[k]  # 0-based already? Let's keep 1-based and subtract, or convert CSR to 0-based.
```
Let's convert everything to 0-based vertices: vertices 0..n-1. State id: parity 0 -> v, parity 1 -> n+v.

```
while h:
    d, s = heappop(h)
    if s >= n: base = s - n; parity = 1
    else: base = s; parity = 0
    ...
```
That branch costs time. Let's instead handle by: `b = s % n`? Modulo is fine but branch is fine too.

Alternatively, encode state as 2*v + parity? Then neighbors computation: hmm.

Let me just write:

```
while h:
    d, s = heapq.heappop(h)
    if d != dist[s]: continue
    if s == target0 or s == target1:
        print(d); return
    if s < n:
        lo, hi = fs[s], fs[s+1]
        for k in range(lo, hi):
            t = fsadj[k]
            nd = d+1
            if nd < dist[t]:
                dist[t] = nd
                heappush(h, (nd, t))
        t = s + n
        nd = d + x
        if nd < dist[t]:
            dist[t] = nd
            heappush(h, (nd, t))
    else:
        b = s - n
        lo, hi = rs[b], rs[b+1]
        for k in range(lo, hi):
            t = n + rsadj[k]
            nd = d+1
            if nd < dist[t]:
                dist[t] = nd
                heappush(h, (nd, t))
        t = b
        nd = d + x
        if nd < dist[t]:
            dist[t] = nd
            heappush(h, (nd, t))
```

This should be OK. To speed up, we can use local variable bindings.

Optimization: The parity-0 layer with cost 1 edges and parity-1 layer with cost 1 edges — since all move edges cost 1, we could use a different approach: process with a deque-like structure? Actually, we can think of Dijkstra where the "flip" edge has weight X. Hmm, one nice trick: since move edges have weight 1, we can do BFS within a "level" of distance d... but flips have arbitrary weight so dist values vary.

Alternative faster approach: Note that the total answer is min over paths. We could think of it as: dist values are of form a + b*X where a = number of moves, b = number of flips. Hmm.

Actually here's a neat approach: do a Dijkstra where we process by "number of flips" buckets? Hmm, complicated. Let's just do heapq Dijkstra but optimize: use `heapq` with encoded integers: push `d * (2n) + s`? Since d can be up to ~2e14, encoding d*K+s with K=2n might work with Python big ints anyway (Python ints handle it). Using tuples comparison is slower than int comparison. Encoding: `push(d * M2 + s)` where M2 = 2*n. Then decode: s = code % M2, d = code // M2. Div/mod is expensive too. Hmm. Maybe just use tuples.

Let me estimate: total pushes bounded by number of edge relaxations ~ 8e5 plus. heapq operations ~1e6 total: heappush/heappop each ~1µs-ish for tuples... realistically Python heapq is maybe 0.5-1.5 µs per operation. So ~1-2 seconds. Plus loop overhead for iterating over adjacency ~ 8e5 iterations. Total maybe 2-4 seconds. Time limit typically 2s for AtCoder, but here we just need it to be correct; graders here may be lenient. Let's try to optimize reasonably.

Better idea to reduce the work: Reduce the state graph. Note that the number of flips along an optimal path... Hmm.

Alternative approach that's much faster: Since flipping costs X and moving costs 1, and there are at most... hmm.

Let me think about a cleverer algorithm. Think of the answer as: for a path in the 2-layer graph, cost = moves + X * flips. We want minimum.

Observation: Consider the sequence of flips. Between consecutive flips, you move in one orientation. Hmm, there's a known simpler characterization? Let's think about the structure: This is ABC 168 F? No...

Let me search memory: "AtCoder ABC 168 F" is about choosing 3 points. Not this. I think this problem is from AtCoder Beginner Contest 156 F? Hmm no.

Maybe it's "AGC 044 ..."? Or "ABC 219"? Actually I think it might be "Panasonic Programming Contest 2020 F"? Hmm.

Let me just go with the Dijkstra. Actually, wait. Let me reconsider: is there a subtlety about whether you might reverse edges while... no.

Hmm, but let me double check sample 4 with the model to be safe, maybe by reasoning.

Sample 4: N=20, M=13, X=5. Edges:
1->3
14->18
18->17
12->19
3->5
4->6
13->9
8->5
14->2
20->18
8->14
4->9
14->8

Start at 1, target 20. Answer 21.

Let's find a path. From 1 (parity 0): 1->3. From 3 (parity 0): 3->5. From 5: no out-edges. So flip at 5 (cost X=5). From (5,1): predecessors of 5: 3, 8. Go to 8 (cost 1). From (8,1): predecessors of 8: 14. Go to 14 (cost 1). From (14,1): predecessors of 14: 8. Only 8. So we can flip: (14,0) cost 5. From 14 parity 0: successors: 18, 2, 8. Go to 18 (cost 1). From (18,0): successors: 17. Go to 17 (cost 1). From 17: no successors. Flip (17,1) cost 5: predecessors of 17: 18. Hmm dead end-ish. Let's go from 18 flip? Hmm, we need to reach 20. Which edges go into 20? None! Edge 20->18. So to reach 20, we must traverse edge 20->18 backwards, i.e., in parity-1 state we need edge into 20 in original... wait. In parity 1, from v we can go to u if original edge u->v exists. To go from 18 to 20, we need original edge 20->18 which exists. So in parity 1, from 18 we can go to 20. 

So: reach 18 in parity 1 with minimal cost, then +1.

Cost: path: 1->3 (1), 3->5 (1), flip (X=5) → (5,1), 5→8 backwards (1), 8→14 backwards (1), flip (5) → (14,0), 14→18 (1), 18→17? no we need flip at 18: flip (5) → (18,1), 18→20 (1). Total: 1+1+5+1+1+5+1+5+1 = 21. Yes! Answer 21. 

So the model is confirmed.

Now let's write efficient code.

Implementation details for speed:
- Read all input at once.
- Build CSR arrays.

Let me write the CSR build efficiently using sorting? Actually using counting sort loops. With m up to 2e5, plain Python loops are OK (~0.1s each).

Let me write:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    # edges
    us = list(map(int, data[3:3+2*m:2]))
    vs = list(map(int, data[4:4+2*m:2]))
    # convert to 0-based
    # forward CSR
    fstart = [0]*(n+1)
    rstart = [0]*(n+1)
    for u in us:
        fstart[u] += 1   # will do prefix
    for v in vs:
        rstart[v] += 1
    # prefix sums
    # fstart[i] = number of edges from i; build adjacency offsets
    # Use running offset arrays
    fadj = [0]*m
    radj = [0]*m
    # compute start offsets
    fpos = [0]*(n+1)
    s = 0
    for i in range(n):
        fpos[i] = s
        s += fstart[i]
    fpos[n] = s
    ...
```

Hmm, simpler: build start arrays as prefix sums of counts, then fill with a separate position array.

```
    # counts
    fcnt = [0]*(n+1)
    rcnt = [0]*(n+1)
    for u in us: fcnt[u+1]+=1
    for v in vs: rcnt[v+1]+=1
    # prefix
    for i in range(1, n+1):
        fcnt[i]+=fcnt[i-1]
        rcnt[i]+=rcnt[i-1]
    fpos = fcnt[:]  # copy: fpos[i] is next free slot for vertex i
    rpos = rcnt[:]
    fadj=[0]*m; radj=[0]*m
    for i in range(m):
        u = us[i]-1; v = vs[i]-1
        p = fpos[u]; fadj[p]=v; fpos[u]=p+1
        p = rpos[v]; radj[p]=u; rpos[v]=p+1
```
Note after filling, fpos[u] = fcnt[u+1] = end index. So start index for u is fcnt[u], end is fcnt[u+1]. Good, since we used fpos = copy of fcnt where fcnt[u] is start.

Wait: fcnt after prefix: fcnt[i] = number of edges from vertices 0..i-1. So fcnt[u] is start offset for u, fcnt[u+1] is end offset for u. And fpos initial copy = fcnt, so fpos[u] starts at fcnt[u]. Correct.

Then Dijkstra:

```
    INF = float('inf')
    N2 = 2*n
    dist = [INF]*N2
    dist[0] = 0
    t0 = n-1
    t1 = N2-1
    h = [(0,0)]
    while h:
        d, s = heappop(h)
        if dist[s] < d: continue
        if s == t0 or s == t1:
            sys.stdout.write(str(d)+"\n"); return
        if s < n:
            i = fcnt[s]; j = fcnt[s+1]
            while i < j:
                t = fadj[i]; i += 1
                nd = d+1
                if nd < dist[t]:
                    dist[t] = nd
                    heappush(h, (nd, t))
            t = s+n
            nd = d+x
            if nd < dist[t]:
                dist[t] = nd
                heappush(h, (nd, t))
        else:
            b = s-n
            i = rcnt[b]; j = rcnt[b+1]
            while i < j:
                t = n + radj[i]; i += 1
                nd = d+1
                if nd < dist[t]:
                    dist[t] = nd
                    heappush(h, (nd, t))
            nd = d+x
            t = b
            if nd < dist[t]:
                dist[t] = nd
                heappush(h, (nd, t))
```

One optimization: avoid pushing duplicate states. Could add an "visited" set. Standard: skip if dist[s] < d. That handles it.

Another optimization: instead of the `if s < n` branch with subtraction, we can note that both layers have similar structure. Fine.

Potential speed-up: Instead of Dijkstra with tuples, we could exploit the structure: all move edges have weight 1, flip edges weight X. Since X >= 1. If X == 1, then all edges weight 1 → BFS with deque. General case: we can do a Dijkstra with a "bucket queue"? Distances are bounded by maxdist ~ (moves + flips*X). Hmm.

Actually here's a neat idea: run Dijkstra but process by "flip count" levels: since flip weight X is fixed, and move weights are 1, distances = m + k*X where k = number of flips. For a fixed number of flips k, the minimum number of moves... hmm, we could do BFS in each layer. Actually a cleaner approach: Dijkstra where nodes are processed in order of d. Using heapq is simplest. Let's just also consider: number of pops could be up to 4e5 with each having maybe up to a few edges → total relaxations 8e5 + 8e5 cross... fine.

Actually, we could speed up by using a different technique: multi-level approach with `deque` per distance value... Let's just do heapq, it's fine.

Hmm, but let me consider a potentially much better approach to reduce state space and edge count: note that in the parity-1 layer, moving along predecessor edges. We could reduce: Actually there's a known trick: the answer equals min over k of something... let's not.

One more thought about correctness: We must guarantee we reach N. The problem says it's reachable, so Dijkstra will find it.

Also, we could early-exit when popping either target state.

Memory: lists of size 2e5 and 4e5 — fine.

Let me also handle potential input format issues: The input may have extra whitespace/newlines; using split() handles it.

Let's also handle the case where reading data slices: data[3:3+2*m:2] gives u values, data[4:3+2*m:2] gives v values. Let me be careful: total tokens = 3 + 2m. us = data[3::2] would include tokens at indices 3,5,7,... which are u's (since pairs start at 3). Actually indices: 0,1,2 header; then 3=u1,4=v1,5=u2,6=v2,... So u's at odd... indices 3,5,7,... i.e., data[3::2] gives indices 3,5,7,...,which are exactly u's. And v's at data[4::2] = 4,6,8,... Yes. So `us = data[3::2]` and `vs = data[4::2]` if exactly 3+2m tokens. Safer: `us = list(map(int, data[3:3+2*m:2]))`, `vs = list(map(int, data[4:4+2*m:2]))`.

Let me write the final code with local variable optimizations inside main.

Potential further optimization: use `array` module for fcnt, fadj etc.? Lists of ints are fine.

Let me also consider using bytes-level parsing with int conversion via map — fine.

Let me write final code:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    base = 3
    us = list(map(int, data[base:base+2*m:2]))
    vs = list(map(int, data[base+1:base+2*m:2]))
    fcnt = [0]*(n+2)
    rcnt = [0]*(n+2)
    for u in us:
        fcnt[u] += 1
    for v in vs:
        rcnt[v] += 1
    # now convert to prefix: fcnt[u] currently count of edges from u (0-based). 
```

Hmm careful with 0-based vs 1-based. Let's convert: us0 = [u-1 for u in us]? That's an extra pass but cheap via list comprehension. Alternatively count into index u (1-based) and shift. Let's do:

```
    fc = [0]*(n+1)   # index 1..n
    rc = [0]*(n+1)
    for u in us: fc[u] += 1
    for v in vs: rc[v] += 1
    # prefix sums to get starts for 0-based vertices:
    # vertex (1-based) u's start = sum_{i<u} fc[i]
    fstart = [0]*(n+1)  # fstart[v0] for v0 in 0..n-1, plus fstart[n] = m
    s = 0
    for i in range(1, n+1):
        fstart[i-1] = s
        s += fc[i]
    fstart[n] = s
```
This is two loops of n. Alternatively simpler with 1-based counting and a shift. Let me do it cleanly:

```
    # counts by 0-based vertex
    fc = [0]*(n+1)
    for u in us:
        fc[u-1] += 1   # hmm, u-1 per edge
```

Simplest: build list of 0-based:
```
    us = [int(t)-1 for t in data[3:3+2*m:2]]
    vs = [int(t)-1 for t in data[4:4+2*m:2]]
```
List comprehension with int and -1: 2e5 iterations, fine.

Then:
```
    fc = [0]*(n+1)
    rc = [0]*(n+1)
    for u in us: fc[u+1] += 1
    for v in vs: rc[v+1] += 1
    for i in range(n):
        fc[i+1] += fc[i]
        rc[i+1] += rc[i]
    fadj = [0]*m
    radj = [0]*m
    fpos = fc[:]   # fpos[u] = start offset for u
    rpos = rc[:]
    for i in range(m):
        u = us[i]; v = vs[i]
        p = fpos[u]; fadj[p] = v; fpos[u] = p+1
        p = rpos[v]; radj[p] = u; rpos[v] = p+1
```
After prefix, fc[u] = number of edges from vertices 0..u-1 = start offset of u. fc[u+1] = end. Good.

Combine the fill loop into a single loop over zip(us, vs) to be faster.

Now Dijkstra as above.

Let me also think about whether early termination check should be `if s == t0 or s == t1`. Since we pop in increasing distance order, first pop of target gives answer.

Actually we could simplify by adding both targets to dist check: since target states are n-1 and 2n-1.

Let me finalize:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    end = 3 + 2*m
    us = [int(t)-1 for t in data[3:end:2]]
    vs = [int(t)-1 for t in data[4:end:2]]
    fc = [0]*(n+1)
    rc = [0]*(n+1)
    for u in us:
        fc[u+1] += 1
    for v in vs:
        rc[v+1] += 1
    for i in range(n):
        fc[i+1] += fc[i]
        rc[i+1] += rc[i]
    fadj = [0]*m
    radj = [0]*m
    fp = fc[:]
    rp = rc[:]
    for u, v in zip(us, vs):
        p = fp[u]; fadj[p] = v; fp[u] = p + 1
        p = rp[v]; radj[p] = u; rp[v] = p + 1

    N2 = 2*n
    INF = float('inf')
    dist = [INF]*N2
    dist[0] = 0
    t0 = n-1
    t1 = N2-1
    heap = [(0, 0)]
    push = heappush; pop = heappop
    while heap:
        d, s = pop(heap)
        if dist[s] < d:
            continue
        if s == t0 or s == t1:
            print(d)
            return
        if s < n:
            i = fc[s]; j = fc[s+1]
            nd = d + 1
            while i < j:
                t = fadj[i]
                i += 1
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = s + n
            nd = d + x
            if nd < dist[t]:
                dist[t] = nd
                push(heap, (nd, t))
        else:
            b = s - n
            i = rc[b]; j = rc[b+1]
            nd = d + 1
            while i < j:
                t = n + radj[i]
                i += 1
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = b
            nd = d + x
            if nd < dist[t]:
                dist[t] = nd
                push(heap, (nd, t))

main()
```

Wait, there's a subtle issue: `if dist[s] < d: continue` — if dist[s] == d but we've already processed s (duplicate entries with equal d), we might process twice. That's harmless but wasteful. Could add a `visited` list. Let's add a `done` bytearray:

```
    done = bytearray(N2)
    ...
    if done[s]: continue
    done[s] = 1
```
That avoids duplicate processing. Good.

Also there's a subtle correctness issue about the "move" edges within the same layer: they cost 1 and go forward. Fine.

Hmm, one more consideration: Is it possible that the optimal strategy requires reversing edges while at a vertex in a way not captured? No.

Also: is it possible that a single edge reversal is not global? The problem states it's global. OK.

Another consideration: could it be beneficial to traverse an edge and come back? Dijkstra handles all.

Now, performance concerns: Worst case N=2e5, M=2e5. Total relaxations = 2*M (moves) + 2*N (flips) = 4e5 + 4e5 = 8e5 pushes. Each heappush with tuple ~ 1µs. So ~1-2 s plus overhead. Should be OK-ish.

Could we reduce? An idea: note that the parity-0 layer moves and parity-1 layer moves both cost 1. And flip cost X. We can do a Dijkstra-like algorithm exploiting that all move edges cost 1: Use a monotone priority queue... Since weights are 1 and X, distances take values a + bX. Hmm, alternative: use "bucket queue" indexed by distance modulo something? Distances range up to ~2e5 + 2e5*X ≈ 2e14, too big for bucket array. But we could use the structure: process in increasing d; group states by d. Since move edges increase d by exactly 1 and flip edges by X, we can maintain a dictionary of buckets keyed by d. Then loop over d from 0 upward: process bucket d, then push into buckets d+1 and d+X. But we need to know the next d with non-empty bucket — use a heap of "keys" or just iterate? The max d is bounded by ... hmm, the final answer could be large (like sample 3's 4.3e9), but the number of distinct d values with states is bounded by number of states (4e5), each popped once. So using a dict of buckets plus a heap of keys... that's basically heapq again.

Alternatively, use a dict of buckets and maintain a min-heap of distinct distances (at most 4e5 entries, but pushes only when a new bucket is created). Hmm, that might be slightly faster but complexity similar. Let's just use heapq.

Actually here's a thought: we can reduce the number of heap pushes by noting that all move edges have weight 1: we could use a deque-based BFS-like structure per distance level. Let me think about the algorithm: We process distances in increasing order. For distance d, states at distance d come either from move edges of states at d-1, or flip edges of states at d-X. So maintain a list `cur` of states at distance d. Since moves have weight 1, we can do a BFS layered: but flips jump forward by X which is >= 1. If X == 1, then it's pure BFS with deque — all weights 1. For X > 1, distances form the set {a + bX}. Hmm.

I think heapq is fine. But let me reduce constant: encode heap entries as single integers: code = d * N2 + s. Comparisons of ints are faster than tuples. Decoding requires divmod which is also costly but divmod on big ints is maybe similar cost. Hmm. Actually we can avoid decoding d: we store dist separately, so we only need s = code % N2, and d = dist[s]. So we push `d*N2 + s`? Then pop code, s = code % N2, and d = dist[s]. Since we check `if done[s]: continue` and dist[s] is the final distance, we don't even need d from code. Actually we do need d for relaxation: d = dist[s], which is correct because dist[s] was set to the minimal value before pushing. Yes! So:

```
    code = pop(heap)
    s = code % N2   # or code - (code // N2)*N2
    if done[s]: continue
    done[s] = 1
    d = dist[s]
```
Modulo per pop: 4e5 modulos — cheap-ish. And push: `push(heap, nd*N2 + t)` — one multiply and add. Hmm, versus tuple creation + comparison. Probably similar. Let's just keep tuples for clarity; it's simpler and less error-prone.

Actually, one significant optimization: avoid pushing when dist improvement isn't real. Standard.

Alternatively, use a completely different approach: Since all move-edges have weight 1, and flip edges have weight X, we can think: answer = min over k (number of flips) ... Let me think about an approach based on BFS per layer parity? Hmm.

Alternative approach: Note that a path in the 2-layer graph alternates. Let's define: we want min (a + b*X). We could compute for each vertex the minimal cost. Dijkstra is the natural approach.

I'll go with heapq Dijkstra with tuple entries but I'll try to minimize overhead.

Let me reconsider: maybe there's a neat optimization: we can merge the flip edge into the "same vertex" handling: For state s < n (parity 0), neighbors: forward neighbors + n+s. For s >= n: predecessors + n... Fine as written.

One more micro-optimization: Instead of `b = s - n` and `t = n + radj[i]`, we could store radj entries already offset by n (i.e., store n+u in radj). That saves an addition per edge traversal. Let's do that: radj stores target states directly. Similarly fadj stores states directly (already 0-based < n). Good idea.

So radj[p] = n + u.

Let me finalize code:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    end = 3 + 2*m
    us = [int(t) - 1 for t in data[3:end:2]]
    vs = [int(t) - 1 for t in data[4:end:2]]
    fc = [0]*(n+1)
    rc = [0]*(n+1)
    for u in us:
        fc[u+1] += 1
    for v in vs:
        rc[v+1] += 1
    for i in range(n):
        fc[i+1] += fc[i]
        rc[i+1] += rc[i]
    fadj = [0]*m
    radj = [0]*m
    fp = fc[:]
    rp = rc[:]
    for i in range(m):
        u = us[i]; v = vs[i]
        p = fp[u]; fadj[p] = v; fp[u] = p+1
        p = rp[v]; radj[p] = n+u; rp[v] = p+1

    N2 = 2*n
    INF = float('inf')
    dist = [INF]*N2
    dist[0] = 0
    t0 = n-1
    t1 = N2-1
    done = bytearray(N2)
    heap = [(0, 0)]
    push = heappush; pop = heappop
    while heap:
        d, s = pop(heap)
        if done[s]:
            continue
        done[s] = 1
        if s == t0 or s == t1:
            sys.stdout.write(str(d))
            return
        if s < n:
            nd = d+1
            i = fc[s]; j = fc[s+1]
            while i < j:
                t = fadj[i]
                i += 1
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = s+n
            nd2 = d+x
            if nd2 < dist[t]:
                dist[t] = nd2
                push(heap, (nd2, t))
        else:
            b = s-n
            nd = d+1
            i = rc[b]; j = rc[b+1]
            while i < j:
                t = radj[i]
                i += 1
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = b
            nd2 = d+x
            if nd2 < dist[t]:
                dist[t] = nd2
                push(heap, (nd2, t))

main()
```

Note: since `done[s]` check replaces the `dist[s] < d` check, and we set done when popping, duplicates with same dist are skipped. Good.

Edge case: n could be... N >= 2, so t0 = n-1 >= 1, distinct from start 0. Good.

Also careful: if the graph has self-loops or multi-edges — fine.

Hmm, one more: what if we should print with newline; either is fine.

Let me double check the slice for us/vs when there might be trailing tokens: data[3:end:2] with end = 3+2m gives indices 3,5,...,3+2m-2 → that's m items. data[4:end:2] gives 4,6,...,3+2m-1 → m items. Good.

Also, potential issue: if the input has fewer tokens due to formatting (unlikely).

Let me also consider recursion/perf: fine.

Now, one more thought about whether the 2-layer model could be wrong in a subtle way: the problem says "Reverse the direction of all edges. This incurs a cost of X. More precisely, if and only if there was a directed edge from v to u immediately before this operation, there is a directed edge from u to v immediately after this operation." Yes, global reversal. And state = (vertex, parity). Correct.

Hmm wait, but this problem is listed as fairly hard given the samples with big answers... but the 2-layer Dijkstra is straightforward. Let me reconsider sample 3's answer to double check it's the minimum, not just a feasible path. My computed 7X+7 matched exactly the expected output, so the model gives the right answer at least there. Good.

Actually hold on. Let me reconsider whether the model is right regarding the reachability guarantee statement: "for the given graph, you can reach vertex N from vertex 1 by repeating these operations" — in the 2-layer graph, since both layers contain the same edge set (forward layer: original edges; backward layer: reversed edges), reachability from vertex 1 to N in the union of G and reverse(G) is exactly the condition. Good.

Let me also double-check: is there any restriction that you can't reverse edges arbitrarily many times? No.

I'm fairly confident. Let me also think about whether we can reduce work further using the observation that X is fixed and possibly large: If X > (something), then flips are expensive... not needed.

Let me consider performance more concretely for worst case: M=2e5 edges, N=2e5. Suppose the answer requires exploring all states. Heap operations: each successful relaxation pushes. Upper bound on pushes: each edge relaxed at most... In Dijkstra with a lazy heap, an edge (u,v) can cause a push only when u is popped and relaxed, and u is popped only once (done check). So total pushes ≤ total edges = 8e5. Pops ≤ 8e5+1. So ~1.6e6 heap ops. At ~0.7µs each → ~1.1s. Plus loop overhead. Probably ~2-3 s total in CPython. Acceptable presumably.

Could speed up by using `array` for dist? List of floats INF... we can use big ints. Comparison `nd < dist[t]` with int vs float INF works.

Alternative speedup: Use the structure to do BFS with a "dial" structure. Let me think whether it's worth implementing to be safe. Hmm.

Alternative faster algorithm idea: Since all intra-layer edges have weight 1, we can do the following: Let f0[v] = shortest distance using only forward moves (BFS from 1 in G), f1[v] = BFS from 1 in reverse(G). Hmm, but paths can alternate multiple times.

Let me think about a smarter decomposition. Claim: in an optimal path, the orientation switches at most... hmm, could be many times? Let's think: Suppose the path is: forward moves, then flip, backward moves, flip, forward moves... Could an optimal path use many alternations? Yes possibly. E.g., a path that goes forward, flips, backward, flips, forward — 2 flips. In general, could be many. But each alternation costs X.

Hmm, here's a thought: The number of flips in the optimal path is at most... unbounded a priori but bounded by N-ish in Dijkstra terms.

Let's just go with Dijkstra.

Alternatively, a potentially significant optimization: use a hybrid where we use a deque-based approach for weight-1 edges within a level. Implement Dijkstra with "distance buckets" dict: `buckets = defaultdict(deque)`, and a heap of distances that have been scheduled... Meh.

Actually, here's a cleaner idea exploiting weight structure: Since all move edges cost 1 and flip edges cost X, and X ≥ 1: consider processing in order of number of flips. Hmm, but the number of moves between flips varies.

Alternative: Think of it as a shortest path where we can do a BFS on the "layer" structure: For a fixed parity state s and distance d... hmm.

OK let me just go with heapq. Actually, let me add a small optimization: since many states will be reachable with small move-counts, early termination on target helps in many cases.

Another optimization: we can avoid the flip push when the target parity state is already done — handled by the dist check mostly.

I'll also add sys.setrecursionlimit — not needed.

One more consideration: reading with `data[3:end:2]` creates slices; using list comprehension with int() — 4e5 int conversions, fast (~0.1s).

Final code below.

Let me also handle a potential edge case: what if a token count mismatch (e.g., m lines but with extra tokens)? Not a concern.

Also, we should handle the possibility that input's first line might have the numbers spread — split handles.

Write final answer.

Actually, let me reconsider the inner loop: using `while i < j` with index increments vs `for t in fadj[i:j]` slicing. Slicing creates a list but iteration is faster in C. `for t in fadj[i:j]` — slicing is O(j-i) which is fine, and the loop is faster. Total work of slicing across all pops = O(total edges) = 4e5 elements. That's likely faster than the manual index loop. Let's use slicing:

```
        if s < n:
            nd = d+1
            for t in fadj[fc[s]:fc[s+1]]:
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
```
Yes, cleaner and faster.

Similarly for reverse: `for t in radj[rc[b]:rc[b+1]]`.

Good. Final code.

One more micro thing: bind `dist` and `push` locally (already local since inside main).

Final answer.
</thinking>

## Analysis

The key observation: the **only** thing that matters about the "reverse all edges" operation is the **parity** of how many times it has been applied. After an even number of reversals the graph is the original one; after an odd number it is the complete reverse.

So build a graph with **2N states**: `(v, 0)` = at vertex `v` with original orientation, `(v, 1)` = at vertex `v` with all edges reversed.

- From `(v,0)` you can move to `(u,0)` if edge `v→u` exists — cost 1.
- From `(v,1)` you can move to `(u,1)` if edge `u→v` exists in the original graph (cost 1) — since that edge is now `v→u`.
- From `(v,0)` ↔ `(v,1)` with cost `X`.

Then just run Dijkstra from `(1,0)` until any `(N,·)` state is popped. All move edges have weight 1 and flip edges weight X, so with CSR adjacency + lazy heapq this is efficient (≈4·10⁵ nodes, ≈8·10⁵ edges).

Verification on sample 3: the optimal route needs 7 moves and 7 flips → `7·613566756 + 7 = 4294967299` ✔ (sample 4 needs `4 moves… ` → `21` ✔).

```python
import sys
from heapq import heappush, heappop


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    end = 3 + 2 * m
    us = [int(t) - 1 for t in data[3:end:2]]
    vs = [int(t) - 1 for t in data[4:end:2]]

    # CSR of forward adjacency (states 0..n-1)
    fc = [0] * (n + 1)
    rc = [0] * (n + 1)
    for u in us:
        fc[u + 1] += 1
    for v in vs:
        rc[v + 1] += 1
    for i in range(n):
        fc[i + 1] += fc[i]
        rc[i + 1] += rc[i]

    fadj = [0] * m
    radj = [0] * m          # store predecessor states already offset by n
    fp = fc[:]
    rp = rc[:]
    for i in range(m):
        u = us[i]; v = vs[i]
        p = fp[u]; fadj[p] = v; fp[u] = p + 1
        p = rp[v]; radj[p] = n + u; rp[v] = p + 1

    N2 = 2 * n
    INF = float('inf')
    dist = [INF] * N2
    dist[0] = 0
    t0 = n - 1
    t1 = N2 - 1
    done = bytearray(N2)
    heap = [(0, 0)]
    push = heappush
    pop = heappop

    while heap:
        d, s = pop(heap)
        if done[s]:
            continue
        done[s] = 1
        if s == t0 or s == t1:
            sys.stdout.write(str(d))
            return
        if s < n:
            nd = d + 1
            for t in fadj[fc[s]:fc[s + 1]]:
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = s + n
            nd2 = d + x
            if nd2 < dist[t]:
                dist[t] = nd2
                push(heap, (nd2, t))
        else:
            b = s - n
            nd = d + 1
            for t in radj[rc[b]:rc[b + 1]]:
                if nd < dist[t]:
                    dist[t] = nd
                    push(heap, (nd, t))
            t = b
            nd2 = d + x
            if nd2 < dist[t]:
                dist[t] = nd2
                push(heap, (nd2, t))


main()
```