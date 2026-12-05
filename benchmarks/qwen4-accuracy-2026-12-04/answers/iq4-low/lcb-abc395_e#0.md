<thinking>
Standard: Dijkstra on two states (parity of reversals). State 0: forward edges, state 1: reversed edges. Cost of moving between states is X. Build adjacency for both graphs.

Implement with heapq.

Let me write efficient code.

Read input fast with sys.stdin.buffer.

Graph as adjacency lists (arrays). Use CSR for speed.

Code:

import sys, heapq
def main():
    data = sys.stdin.buffer.read().split()
    idx=0
    n=int(data[0]); m=int(data[1]); x=int(data[2])
    us=[0]*m; vs=[0]*m
    deg0=[0]*(n+1); deg1=[0]*(n+1)
    pos=3
    for i in range(m):
        u=int(data[pos]); v=int(data[pos+1]); pos+=2
        us[i]=u; vs[i]=v
        deg0[u]+=1; deg1[v]+=1
    build CSR: start0 array prefix sums.

Then dijkstra over states 2*(n+1) nodes.

Let me write:

head0 = [0]*(n+2) prefix sums; adjacency array adj0 of size m.

Simpler: use list of lists but with N up to 2e5 it's fine, and M 2e5. List of lists is okay-ish.

Use two lists of lists: g=[[ ] for _ in range(n+1)] and gr similarly. Building 2e5 lists is fine.

Then Dijkstra:

INF=float('inf'); dist=[INF]*(2*(n+1)); dist[0]=0 (state 0 at node 1); also state 1 at node 1 costs X? Actually you can reverse at start too. dist[X index for state1 node1] = X.

Heap with (d, node*2+state) encoding.

Let's code.

while heap: d,u,s = pop; if d>dist... ; if u==n print d; return.
neighbors: for state 0: g[u]; state1: gr[u]. Plus toggle: state 1-state with cost X.

Done.
</thinking>

**Solution approach**

Keep two copies of the state: "edges in original direction" (state 0) and "edges reversed" (state 1). Running Dijkstra over the graph of `2N` states, where an edge traversal costs 1 and switching state costs `X`. The answer is the minimum distance to vertex `N` in either state.

```python
import sys
import heapq

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1]); x = int(data[2])

    # CSR construction for both graphs
    cnt_out = [0] * (n + 2)
    cnt_in = [0] * (n + 2)
    us = [0] * m
    vs = [0] * m
    p = 3
    for i in range(m):
        u = int(data[p]); v = int(data[p + 1]); p += 2
        us[i] = u; vs[i] = v
        cnt_out[u] += 1
        cnt_in[v] += 1

    start0 = [0] * (n + 2)
    start1 = [0] * (n + 2)
    s = 0
    for i in range(1, n + 1):
        start0[i] = s
        s += cnt_out[i]
    start0[n + 1] = s
    s = 0
    for i in range(1, n + 1):
        start1[i] = s
        s += cnt_in[i]
    start1[n + 1] = s

    pos0 = start0[:]
    pos1 = start1[:]
    adj0 = [0] * m
    adj1 = [0] * m
    for i in range(m):
        u = us[i]; v = vs[i]
        adj0[pos0[u]] = v
        pos0[u] += 1
        adj1[pos1[v]] = u
        pos1[v] += 1

    INF = float('inf')
    # state encoding: node * 2 + state
    total = (n + 1) * 2
    dist = [INF] * total
    dist[1 * 2 + 0] = 0  # node 1, forward edges

    heap = [(0, 1 * 2)]
    push = heapq.heappush
    pop = heapq.heappop

    while heap:
        d, code = pop(heap)
        if d > dist[code]:
            continue
        u = code >> 1
        st = code & 1
        if u == n:
            sys.stdout.write(str(d) + "\n")
            return
        # switch state
        nc = (u << 1) | (1 - st)
        nd = d + x
        if nd < dist[nc]:
            dist[nc] = nd
            push(heap, (nd, nc))
        # move along edge
        if st == 0:
            a, b, arr = start0[u], start0[u + 1], adj0
        else:
            a, b, arr = start1[u], start1[u + 1], adj1
        for k in range(a, b):
            w = arr[k]
            nd = d + 1
            cc = (w << 1) | st
            if nd < dist[cc]:
                dist[cc] = nd
                push(heap, (nd, cc))

    # shouldn't happen (guaranteed reachable)
    print(min(dist[n * 2], dist[n * 2 + 1]))

main()
```