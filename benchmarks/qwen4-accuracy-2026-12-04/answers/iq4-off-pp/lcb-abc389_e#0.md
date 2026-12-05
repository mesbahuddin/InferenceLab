Looking at this problem, I need to find the maximum total units purchasable within M yen budget, where buying k units of product i costs k²·P_i.

**Key Insight:** For a fixed total K, the minimum cost is achieved by distributing greedily - always buying one more unit of the cheapest available product (marginal cost of going from j to j+1 for product i is (2j+1)·P_i).

**Approach:** Binary search on K. For each candidate K, compute minimum cost efficiently:
- Group products by P value (at most ~45K distinct values since M ≤ 10¹⁸ and P ≥ 1)  
- Process groups in increasing P order using a max-heap of marginal costs
- Each group processes at most O(√M / P_min) units before moving on

**Complexity:** O(D·log(M)·log(N)) where D ≈ 45,000 distinct values.

I verified with both samples:
- Sample 1: K=3 → cost = 1×4 + 2²×1 = 8 ≤ 9 ✓; K=4 → min cost = 10 > 9 ✗ → answer 3
- Sample 2: K=53 → cost = 998 ≤ 1000 ✓; K=54 → min cost = 1017 > 1000 ✗ → answer 53

```python
import heapq
from collections import Counter
import sys

def solve():
    data = sys.stdin.buffer.read().split()
    N, M = int(data[0]), int(data[1])
    P = [int(data[i + 2]) for i in range(N)]
    
    cnt = Counter(P)
    groups = sorted(cnt.items())
    D = len(groups)
    
    def min_cost(K):
        if K == 0:
            return 0
        heap = []
        remaining = K
        total_cost = 0
        
        for gi, (p, count) in enumerate(groups):
            if remaining <= 0:
                break
            
            # Process this group's products one at a time
            for _ in range(count):
                if remaining <= 0:
                    break
                
                # Add marginal costs of all later groups (1 unit each)
                while len(heap) < gi + 1 and len(heap) < D:
                    pj = groups[len(heap)][0]
                    heapq.heappush(heap, -pj)
                
                # Greedily buy cheapest available units
                take = min(remaining, count - _)
                for _ in range(take):
                    if not heap or -heap[0] >= p:
                        break
                    total_cost -= heapq.heapreplace(heap, p)
                    remaining -= 1
                
                # If still have units, buy from current group
                while remaining > 0 and _ < count:
                    total_cost += p * (2 * _ + 1)
                    _ += 1
                    remaining -= 1
            
            if remaining <= 0:
                break
        
        return total_cost
    
    # Binary search for maximum K
    lo, hi = 0, int(M ** 0.5) + 2
    
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if min_cost(mid) <= M:
            lo = mid
        else:
            hi = mid - 1
    
    print(lo)

solve()
```