Looking at this problem, I need to find the maximum shortest distance from vertex 1 to N by choosing exactly K edges to set weight=1.

**Key Insight:** For a given target distance `d`, I can binary search on it. The question becomes: "Can I achieve shortest distance ≥ d?" 

For a fixed `d`, I greedily find the maximum number of edges I can set to 0 while keeping all paths from 1→N having length ≥ d. If this max count ≥ M-K (edges we're allowed to keep at 0), then `d` is achievable.

**Algorithm for checking distance ≥ d:**
- Process vertices in topological order (DAG)
- For each vertex, track minimum distance from source using edges that must be weight=1
- For outgoing edges: if the edge's current min-distance already guarantees distance ≥ d to N, we can set it to 0; otherwise it must be weight=1

**Verification with examples:**
- Example 1: d=1 → can zero out 2 edges (M-K=1), achievable. d=2 → can only zero 0 edges, not achievable. Answer=1 ✓
- Example 2: d=2 → can zero out 1 edge (M-K=1), achievable. d=3 → can only zero 0 edges. Answer=2 ✓  
- Example 3: d=1 → must set both parallel edges to 1 (both needed), but K=1 < 2. Not achievable. Answer=0 ✓

```python
import sys
from collections import deque

def solve():
    data = sys.stdin.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    M = int(data[idx]); idx += 1
    K = int(data[idx]); idx += 1
    
    edges = []
    for j in range(M):
        u = int(data[idx]) - 1; idx += 1
        v = int(data[idx]) - 1; idx += 1
        edges.append((u, v))
    
    adj = [[] for _ in range(N)]
    in_degree = [0] * N
    for j, (u, v) in enumerate(edges):
        adj[u].append(j)
        in_degree[v] += 1
    
    # Topological sort
    queue = deque()
    topo_order = []
    temp_in = list(in_degree)
    for i in range(N):
        if temp_in[i] == 0:
            queue.append(i)
    while queue:
        u = queue.popleft()
        topo_order.append(u)
        for j in adj[u]:
            v = edges[j][1]
            temp_in[v] -= 1
            if temp_in[v] == 0:
                queue.append(v)
    
    def can_achieve(d):
        INF = float('inf')
        dist_from_1 = [INF] * N
        dist_to_N = [INF] * N
        dist_from_1[0] = 0
        dist_to_N[N - 1] = 0
        
        # Compute dist_to_N using all edges (shortest path)
        for u in reversed(topo_order):
            for j in adj[u]:
                v = edges[j][1]
                if dist_to_N[v] + 1 < dist_to_N[u]:
                    dist_to_N[u] = dist_to_N[v] + 1
        
        # Process vertices in topological order
        zeroed_count = 0
        for u in topo_order:
            if dist_from_1[u] == INF:
                continue
            for j in adj[u]:
                v = edges[j][1]
                if dist_to_N[v] == INF:
                    continue
                
                # Can we set edge j to 0?
                if dist_from_1[u] + dist_to_N[v] >= d:
                    zeroed_count += 1
                else:
                    # Must be weight 1
                    new_dist = dist_from_1[u] + 1
                    if new_dist < dist_from_1[v]:
                        dist_from_1[v] = new_dist
        
        return zeroed_count >= M - K
    
    lo, hi = 0, N - 1
    result = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        if can_achieve(mid):
            result = mid
            lo = mid + 1
        else:
            hi = mid - 1
    
    print(result)

solve()
```