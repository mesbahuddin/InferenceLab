<thinking>
Classic problem: AtCoder ABC ... "Reverse and Go"? Actually it's ABC 231 F? Let me recall: This is AtCoder "AGC ..."? It's the problem where you do Dijkstra on 2N states: (vertex, orientation). Reversing costs X each time, so only two orientations matter (parity of reversals). Since reversing twice returns to original, optimal is either original orientation (cost 0 extra) or reversed orientation (cost X extra). Because you'd never reverse more than once in a "phase"? Actually the known solution: Dijkstra over states (v, s) where s ∈ {0,1} indicating orientation, edge cost 1 for moving along an edge in current orientation, and cost X to switch orientation at a vertex. The answer is min dist[(N,0)], dist[(N,1)]. But wait — switching orientation back and forth: is state with more than 2 possible useful? No, because states (v, s) with s in {0,1} covers it; flipping twice returns to original state with cost 2X ≥ 0, so it's never beneficial. So Dijkstra on 2N nodes with edges: for orientation 0, edge u->v with cost 1 using forward graph; for orientation 1, using reverse graph (cost 1 for traversing reversed edge); and switch cost X between (v,0) and (v,1) for each v.

Wait, but careful: after reversing, moving along a reversed edge costs 1, so in state 1 you traverse edges backwards. That's exactly the standard solution.

Hmm, but there's a subtlety: known solution for this problem (ABC 226 F? or "Reverse Costs"?) Let me think: This is AtCoder ABC 236 ... Actually I recall problem "AtCoder Beginner Contest 213 F"? Hmm. Let me just verify with samples.

Sample 1: N=5, X=5. Answer 4 = just moving forward along path 1->2->4->3->5 with 4 edges. Dijkstra with states gives 4. Correct.

Sample 2: X=1: path 1->2 (cost 1), reverse (cost 1), now edges reversed: edge 2->... wait reversing all edges: edge 3->5 becomes 5->3, edge 1->2 becomes 2->1, edge 2->4 becomes 4->2, edge 3->1 becomes 1->3, edge 4->3 becomes 3->4, edge 5->2 becomes 2->5. So from 2, after reversal, we can go 2->1 or 2->5. Move to 5: cost 1. Total 3. Dijkstra: state (1,0) dist 0; move to (2,0) cost 1; flip to (2,1) cost 1+X=2; move (2,1)->(5,1) cost 1 => total 3. Answer min(…, 3)=3. Correct.

Sample 3: answer 4294967299 which is huge — requires multiple reversals? Let's check: X = 613566756. Hmm, 4294967299 = ... Let's see 4294967299 = 7*613566756 = 4294967292, plus 7 = 4294967299. Yes! 7X + 7 = 4294967299. So 7 reversals and 7 moves. But with state space {0,1}, you can only reverse once net... Hmm, but net orientation matters only — reversing twice returns to same state but costs extra. So 7 reversals would be needed if... hmm.

Wait, so with parity-based states, 7 reversals gives net orientation 1, but you could do just 1 reversal and get the same orientation with lower cost. Unless the path requires alternating directions in a non-trivial way... Hmm. Actually the state space of (vertex, orientation parity) with edge cost 1 and flip cost X: any walk in this expanded graph corresponds to a valid sequence of operations? Let's think: a path in expanded graph visiting (v0,0),(v1,0),...,(vk,1),... The actual operation sequence: reverse when orientation changes. That's fine. So a path with 7 flips in the expanded graph corresponds to a walk with 7 reversals... but any walk with flips at orientations could be simplified? Actually the shortest path in the expanded graph automatically gives the minimum. So if the shortest path in the expanded graph uses 7 flips, that's a weird case, but Dijkstra would find it only if it's optimal. Hmm, could a shortest path use 2 flips at the same vertex? Flipping twice at the same vertex costs 2X and returns to the same state — never beneficial. But flipping at different vertices with intervening moves... e.g., go 0-orientation, flip to 1, move, flip back to 0. Is that ever optimal? In expanded graph, that's a walk with 2 flips. But then it's equivalent to... hmm, the point is Dijkstra handles all cases correctly since the expanded graph state space correctly models the problem: state (current vertex, current orientation), and the answer is min over dist[(N,0)], dist[(N,1)]. This is a correct model because the operation set is exactly: move along edge in current orientation (cost 1), flip orientation (cost X). The state space is 2N states (orientation parity determines orientation since flipping twice returns). So Dijkstra on this graph gives the exact answer. So the 7-flip path... hmm, but if flipping is at most once net, the count could still be > 1 in a shortest path? No — a shortest path won't revisit a state. If state (v,0) appears twice in a shortest path... it wouldn't be shortest. Hmm, with 7 flips, the orientation sequence alternates 0,1,0,1,0,1,0,1 — states visited could be distinct. Is it possible? Suppose moving along orientation 0 edges is expensive... Hmm, actually it doesn't matter for correctness. Dijkstra on 2N states is correct.

Wait, but sample 3's answer suggests 7 moves and 7 flips. Let me verify: graph edges: 2->1, 2->3, 4->3, 4->5, 6->5, 6->7, 8->7. Start at 1, want to reach 8.

Forward from 1: no outgoing edges. So flip (cost X) → reversed edges: 1->2, 3->2, 3->4, 5->4, 5->6, 7->6, 7->8. From 1 in reversed orientation: move to 2 (cost 1). Then from 2, reversed-orientation outgoing edges: none (2->1 and 2->3 reversed become 1->2 and 3->2). So flip back (cost X) at vertex 2: now orientation 0: from 2, edges 2->1, 2->3. Move to 3 (cost 1). Then flip (X) at 3: reversed orientation: from 3, reversed edges 3->2, 3->4. Move to 4 (cost 1)? Wait in reversed orientation we move backwards along original edges: original 4->3 reversed means 3->4 in reversed orientation. Yes. Then flip (X) at 4: original orientation: 4->3, 4->5. Move to 5. Then flip (X): reversed: 5->4, 5->6. Move to 6. Then flip (X): original: 6->5, 6->7. Move to 7. Then flip (X): reversed: 7->6, 7->8. Move to 8. Total flips = 7, moves = 7, cost = 7X + 7. Yes matches. Great, so 2N-state Dijkstra is correct.

So implement Dijkstra on 2N nodes with adjacency using arrays for speed. N, M up to 2e5. Use heapq.

Implementation: build CSR for forward and reverse adjacency. Then nodes indexed v (orientation 0) and N+v (orientation 1). Edge (v,0)->(u,0) cost 1 for each forward edge v->u. Edge (N+v,1)->(N+u,1) cost 1 for each reverse edge v->u (i.e., forward edge u->v). Flip edges: (v,0)<->(N+v,1) cost X.

To be efficient, avoid building explicit flip edges in CSR: handle them in Dijkstra relaxation (neighbor N+v with cost X from v and vice versa).

Let me write efficient code:

```python
import sys, heapq
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    us = data[2::1]  # careful
```

Let's parse: idx=3; edges arrays.

Build CSR:
```
head = [0]*(n+2)
for i in range(m): u = ..., v = ...
```
Use arrays of ints. Faster: convert to lists via map(int, ...).

```python
vals = list(map(int, data))
n, m, x = vals[0], vals[1], vals[2]
U = vals[3::2]  # u values
V = vals[4::2]
```
Careful: after the first 3 numbers, pairs (u,v) alternate: index 3 = u1, 4 = v1, 5 = u2, 6 = v2... So U = vals[3:][0::2], V = vals[3:][1::2]. Length m each.

Counting sort for CSR:
```python
cnt = [0]*(n+2)
for u in U: cnt[u] += 1  # forward
```
Better: use loops in Python — m = 2e5, fine.

Build:
```python
start = [0]*(n+2)
s = 0
for i in range(1, n+1):
    start[i] = s
    s += cnt[i]
start[n+1] = s
pos = start[:]  # copy
adj_f = [0]*m
for i in range(m):
    u = U[i]
    adj_f[pos[u]] = V[i]
    pos[u] += 1
```
Same for reverse.

Then Dijkstra with heap. Use dist array of size 2n+1 with INF.

Alternatively, since all edge weights except flips are 1, we could use a more optimized approach but heap Dijkstra with 2N nodes + ~2M edges should be OK in Python (about 4e5 pushes... actually up to 4e5+ pushes). Let's just write it with heapq and inline the flip relaxation.

Optimization: Combine forward and reverse adjacency in one CSR? Since we need to traverse both graphs, and states separate. Let's write:

```python
INF = float('inf')
dist = [INF]*(2*n+2)
dist[0] = 0  # node 0 = vertex 1, orientation 0
dist[n+1] = x  # vertex 1, orientation 1 — flip at start (start orientation? we can flip)
```
Hmm — initial state is vertex 1 with orientation 0 (original). Flipping costs X. So initial: dist[0]=0, dist[n+1]=x.

Then heap = [(0,0),(x,n+1)].

Relaxations: pop (d, node). If d > dist[node]: continue. v = node if node < n+1... Let's define: state id = v (1..n) for orientation 0, and n+v for orientation 1. So:

```python
while heap:
    d, s = heappop(heap)
    if d > dist[s]: continue
    if s > n:
        base = s - n  # vertex
        # orientation 1: traverse reverse edges: reversed edge from base to w exists if forward edge w->base exists
        for i in range(rstart[base], rstart[base+1]):  # CSR of reverse graph: radj contains forward targets? 
```
Hmm, define reverse graph adjacency: rev_adj[base] lists w such that forward edge w->base exists — i.e., predecessors of base. Moving in orientation 1 from base to w costs 1. So the reverse CSR is built with counts on v (target becomes source).

So build both CSRs:
- fwd: for edge u->v, fwd[u].append(v)
- rev: for edge u->v, rev[v].append(u)

Then:
- orientation 0 at vertex u: neighbors fwd[u], cost 1, states fwd[u].
- orientation 1 at vertex u: neighbors rev[u], cost 1, states n+w.

Plus flip: state u <-> state n+u cost x.

Let me write with local variable bindings for speed.

Also handle goal: answer = min(dist[n], dist[2n]) (vertex N with orientation 0 or 1). Actually we can stop early when popping any state with vertex N.

Careful: state indexing: vertex v in 1..n: orientation 0 state = v, orientation 1 state = n+v. So target states: n and 2n.

Let me write code:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    # parse edges
    U = [0]*m; V = [0]*m
    idx = 3
    # faster: 
    it = map(int, data)
    # do manually
```
Simplest: nums = list(map(int, data)); n,m,x = nums[:3]; then U = nums[3::2], V = nums[4::2]. Since total tokens = 3 + 2m, nums[3::2] has m elements, nums[4::2] has m elements. Good.

CSR build:

```python
    fs = [0]*(n+2)
    rs = [0]*(n+2)
    for i in range(m):
        fs[U[i]] += 1
        rs[V[i]] += 1
    # prefix
    fstart = [0]*(n+2)
    rstart = [0]*(n+2)
    a = 0; b = 0
    for i in range(1, n+1):
        fstart[i] = a; a += fs[i]
        rstart[i] = b; b += rs[i]
    fstart[n+1] = a; rstart[n+1] = b
```
Hmm, careful: I want fstart[i] to be start index for vertex i, and fstart[i+1] end. Let me set arrays of length n+2 where fstart[i] for i in 1..n, and fstart[n+1] = m. But then fstart[i+1] used as end — for i=n that's fstart[n+1]=m. Good. But fstart[0] unused.

Actually simpler: build with running positions:

```python
    fpos = fstart[:]  
    rpos = rstart[:]
    fadj = [0]*m
    radj = [0]*m
    for i in range(m):
        u = U[i]; v = V[i]
        p = fpos[u]; fadj[p] = v; fpos[u] = p+1
        q = rpos[v]; radj[q] = u; rpos[v] = q+1
```

Then Dijkstra:

```python
    INF = float('inf')
    dist = [INF]*(2*n+2)
    dist[1] = 0
    dist[n+1] = x
    heap = [(0,1),(x,n+1)]
    target0 = n; target1 = 2*n
    ans = -1
    while heap:
        d, s = heappop(heap)
        if d > dist[s]: continue
        if s == n or s == 2*n:
            print(d); return
        if s <= n:
            # orientation 0 at vertex s
            # flip
            nd = d + x
            t = n + s
            if nd < dist[t]:
                dist[t] = nd; heappush(heap, (nd, t))
            for i in range(fstart[s], fstart[s+1]):
                t = fadj[i]
                if d+1 < dist[t]:
                    dist[t] = d+1; heappush(heap, (d+1, t))
        else:
            v = s - n
            nd = d + x
            t = v
            if nd < dist[t]:
                dist[t] = nd; heappush(heap, (nd, t))
            base = rstart[v]; end = rstart[v+1]
            d1 = d+1
            for i in range(base, end):
                t = n + radj[i]
                if d1 < dist[t]:
                    dist[t] = d1; heappush(heap, (d1, t))
```

Wait: rstart[v+1] — rstart has length n+2 with rstart[n+1] = m. Good.

Note dist array size 2n+2, indices 1..2n. Good.

Note: dist[n+1] initial = x, but wait, if n+1 = 1? No, n ≥ 2 so n+1 ≥ 3 > 1. Also could 1 == 2n? No.

Hmm, one subtlety: is the model complete? The operation "reverse direction of all edges" — the orientation toggles globally. Yes, two states suffice. Also note that the problem says "Reverse the direction of all edges" — this is a global operation, so yes.

Edge case: initial state — you're at vertex 1 in the original orientation. Right.

Performance: m = 2e5, so ~4e5 edge relaxations, heap ops maybe 4e5. Python should handle within a couple seconds. The loops with range indexing are a bit slow but acceptable.

Let me consider using adjacency lists as list-of-lists instead — building CSR with Python loops is fine too. Actually simpler approach: build list of lists:

```python
fadj = [[] for _ in range(n+1)]
radj = [[] for _ in range(n+1)]
for i in range(m):
    fadj[U[i]].append(V[i])
    radj[V[i]].append(U[i])
```
Then inner loop: `for t in fadj[s]:` — this is faster than range indexing. Memory: 2e5 lists, fine.

Even better: use zip for building? Could use itertools. Let's do:

```python
fadj = [[] for _ in range(n+1)]
radj = [[] for _ in range(n+1)]
for u, v in zip(nums[3::2], nums[4::2]):
    fadj[u].append(v)
    radj[v].append(u)
```

That's fine.

Let's also consider using dist as dict? No, list is fine.

Alternatively use a faster approach: 0-1-BFS-ish? The weights are 1 and X. We could do Dijkstra with heap. Fine.

Let me also double check sample 4 mentally? Trust the model.

Let me finalize code with sys.setrecursionlimit not needed.

One more consideration on performance: heap pushes with tuples. Could encode as single integer d * (2n+2) + state to speed up? That's a common optimization. Let's do key = d * BIG + s where BIG = 2n+2. d can be up to ~ (m + n)*X ~ big, but Python ints handle it. Comparing single ints is faster than tuples. Let's do that.

Actually let's keep it readable but reasonably fast. I'll use the encoded approach.

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    U = data[3::2]; V = data[4::2]
    ...
```
data elements are bytes; need ints. Use nums = list(map(int, data)).

Final code:

```python
import sys
from heapq import heappush, heappop

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])
    nums = list(map(int, data))
    n = nums[0]; m = nums[1]; x = nums[2]
    Us = nums[3::2]
    Vs = nums[4::2]
    fadj = [[] for _ in range(n+1)]
    radj = [[] for _ in range(n+1)]
    for i in range(m):
        u = Us[i]; v = Vs[i]
        fadj[u].append(v)
        radj[v].append(u)
    INF = float('inf')
    size = 2*n + 2
    dist = [INF]*size
    B = size
    dist[1] = 0
    dist[n+1] = x
    heap = [0, x*B + (n+1)]
    ...
```

Wait, careful with initial dist[n+1] = x: but is flipping at vertex 1 always allowed? Yes, you can reverse edges any time.

But careful: could the answer path be shorter using dist[1]=0 only? Yes handled.

Heap entries: d*B + s. To decode: s = key % B, d = key // B. Using divmod.

Then loop:
```python
    while heap:
        key = heappop(heap)
        d, s = divmod(key, B)
        if d > dist[s]: continue
        if s == n or s == 2*n:
            sys.stdout.write(str(d)+"\n"); return
        d1 = d + 1
        if s <= n:
            nd = d + x
            t = n + s
            if nd < dist[t]:
                dist[t] = nd
                heappush(heap, nd*B + t)
            for t in fadj[s]:
                if d1 < dist[t]:
                    dist[t] = d1
                    heappush(heap, d1*B + t)
        else:
            v = s - n
            nd = d + x
            if nd < dist[v]:
                dist[v] = nd
                heappush(heap, nd*B + v)
            for t in radj[v]:
                t = n + t
                if d1 < dist[t]:
                    dist[t] = d1
                    heappush(heap, d1*B + t)
```

That looks good. Note: careful that n+1 index exists (size 2n+2 gives indices 0..2n+1). Good.

Also potential issue: `if d > dist[s]` — with encoded ints, d is exact int. Good.

One more optimization: precompute fadj and radj lists; when relaxing, many pushes. It's fine.

Also the loop `for i in range(m)` with Us, Vs; alternatively zip. Use zip(Us, Vs) for speed.

Let me also handle the case where n==... nothing special.

Double-check with sample 3 conceptually: yes.

Let me write final answer.

Actually, one concern: what if the answer requires the state to be at vertex N but with an intermediate... we break at first pop of s==n or s==2n, giving min distance. Correct since Dijkstra pops in increasing distance.

Final code.
</thinking>

## Analysis

The key insight: reversing all edges is a **global** operation, so the graph's orientation is determined by the **parity** of the number of reversals performed. Thus there are only 2 possible graph states:

- **Orientation 0**: original graph
- **Orientation 1**: fully reversed graph

So we build an expanded graph with `2N` states:
- state `v` = at vertex `v` with original orientation
- state `n + v` = at vertex `v` with reversed orientation

Transitions:
- From state `v`, for each original edge `v → u`: go to state `u` with cost 1
- From state `n+v`, for each original edge `u → v` (i.e. each predecessor `u`): go to state `n+u` with cost 1 (since edge is reversed)
- From state `v` ↔ state `n+v`: cost `X` (flip orientation)

Start at state `1` (vertex 1, original orientation) with cost 0 (and state `n+1` with cost `X` after a flip). Answer = first time Dijkstra pops any state with vertex `N` (states `n` or `2n`).

Verification with sample 3: the optimal walk needs 7 moves and 7 flips = `7·613566756 + 7 = 4294967299` ✓ (this shows alternating flips really can occur, which this state model handles naturally).

Implementation details for speed: CSR-free adjacency lists, heap entries encoded as single integers `d * (2N+2) + state`.

```python
import sys
from heapq import heappush, heappop


def main():
    data = sys.stdin.buffer.read().split()
    nums = list(map(int, data))
    n = nums[0]; m = nums[1]; x = nums[2]
    Us = nums[3::2]
    Vs = nums[4::2]

    fadj = [[] for _ in range(n + 1)]   # original graph adjacency
    radj = [[] for _ in range(n + 1)]   # reversed graph adjacency (predecessors)
    for u, v in zip(Us, Vs):
        fadj[u].append(v)
        radj[v].append(u)

    INF = float('inf')
    size = 2 * n + 2
    B = size
    dist = [INF] * size

    dist[1] = 0                 # vertex 1, orientation 0
    dist[n + 1] = x             # vertex 1, orientation 1 (flip once)
    heap = [0, x * B + (n + 1)]

    t0 = n
    t1 = 2 * n

    while heap:
        key = heappop(heap)
        d, s = divmod(key, B)
        if d > dist[s]:
            continue
        if s == t0 or s == t1:
            sys.stdout.write(str(d) + "\n")
            return
        d1 = d + 1
        if s <= n:
            # orientation 0, vertex s: can flip, or move along original edges
            nd = d + x
            t = n + s
            if nd < dist[t]:
                dist[t] = nd
                heappush(heap, nd * B + t)
            for t in fadj[s]:
                if d1 < dist[t]:
                    dist[t] = d1
                    heappush(heap, d1 * B + t)
        else:
            v = s - n
            # orientation 1, vertex v: can flip back, or move along reversed edges
            nd = d + x
            if nd < dist[v]:
                dist[v] = nd
                heappush(heap, nd * B + v)
            for w in radj[v]:
                t = n + w
                if d1 < dist[t]:
                    dist[t] = d1
                    heappush(heap, d1 * B + t)


main()
```