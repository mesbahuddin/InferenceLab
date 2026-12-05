Looking at this problem, I need to find the minimum cost to reach vertex N from vertex 1, where I can traverse edges (cost 1) or reverse all edges (cost X).

**Key Insight:** I model this as a shortest path problem on a graph with 2N states - each vertex v has two states:
- `(v, 0)`: current direction is forward (original edges)
- `(v, 1)`: current direction is reversed

**Transitions:**
- `(v, 0) → (u, 0)` with cost 1: follow original edge v→u
- `(u, 1) → (v, 1)` with cost 1: follow reversed edge u→v (which is original edge v→u)
- `(v, 0) → (v, 1)` with cost X: reverse all edges
- `(v, 1) → (v, 0)` with cost X: reverse all edges back

I use Dijkstra's algorithm with a priority queue.

**Verification with samples:**
- Sample 1 (X=5): Path 1→2→4→3→5 costs 4 (no reversals needed) ✓
- Sample 2 (X=1): Path 1→2, reverse (cost 1), 2→5 in reversed = 1→5 original reversed, cost 3 ✓

```python
import heapq
import sys
from collections import defaultdict

def solve():
    input_data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(input_data[idx]); idx += 1
    M = int(input_data[idx]); idx += 1
    X = int(input_data[idx]); idx += 1
    
    forward = defaultdict(list)
    backward = defaultdict(list)
    
    for _ in range(M):
        u = int(input_data[idx]); idx += 1
        v = int(input_data[idx]); idx += 1
        forward[u].append(v)
        backward[v].append(u)
    
    # State: (vertex, direction) where direction 0=forward, 1=reversed
    # dist[v][d] = minimum cost to reach vertex v in direction d
    INF = float('inf')
    dist = [[INF, INF] for _ in range(N + 1)]
    dist[1][0] = 0
    
    pq = [(0, 1, 0)]  # (cost, vertex, direction)
    
    while pq:
        cost, v, d = heapq.heappop(pq)
        
        if v == N:
            print(cost)
            return
        
        if cost > dist[v][d]:
            continue
        
        # Move along edge in current direction (cost 1)
        if d == 0:
            for u in forward[v]:
                new_cost = cost + 1
                if new_cost < dist[u][0]:
                    dist[u][0] = new_cost
                    heapq.heappush(pq, (new_cost, u, 0))
        else:
            for u in backward[v]:
                new_cost = cost + 1
                if new_cost < dist[u][1]:
                    dist[u][1] = new_cost
                    heapq.heappush(pq, (new_cost, u, 1))
        
        # Reverse direction (cost X)
        other_d = 1 - d
        new_cost = cost + X
        if new_cost < dist[v][other_d]:
            dist[v][other_d] = new_cost
            heapq.heappush(pq, (new_cost, v, other_d))

solve()
```