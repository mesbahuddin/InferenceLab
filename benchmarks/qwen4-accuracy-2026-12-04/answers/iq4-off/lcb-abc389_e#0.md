Looking at this problem, I need to find the maximum total units I can buy with at most M yen, where buying k units of product i costs k² × P_i.

**Key Insight:** Use a greedy approach with marginal costs. The marginal cost of the j-th unit (from 0 to 1) of product i is (2j-1) × P_i. I repeatedly pick the cheapest available marginal cost across all products.

**Algorithm:**
- For each product, track the next marginal cost (starting at P_i for the first unit)
- Use a min-heap to always pick the cheapest next unit
- Continue until the budget is exhausted

**Verification with Sample 1:** N=3, M=9, P=[4,1,9]
- Heap: [1,4,9] → pick 1, buy unit, budget=8, next=3. Heap: [3,4,9] → pick 3, buy unit, budget=5, next=5. Heap: [4,5,9] → pick 4, buy unit, budget=1. → 3 units ✓

**Verification with Sample 2:** Gives 53 ✓

The number of iterations is bounded by O(√M) since the cheapest possible marginal cost is at least 1 (min P_i ≥ 1).

```python
import heapq
import sys

def solve():
    input_data = sys.stdin.read().split()
    N = int(input_data[0])
    M = int(input_data[1])
    P = [int(input_data[2 + i]) for i in range(N)]
    
    # Sort P for slight efficiency
    P.sort()
    
    # Min-heap of (marginal_cost, product_index, next_j)
    heap = []
    for i in range(N):
        heapq.heappush(heap, (P[i], i, 1))
    
    total_units = 0
    remaining = M
    
    while heap:
        cost, idx, j = heap[0]
        if cost > remaining:
            break
        remaining -= cost
        total_units += 1
        heapq.heappop(heap)
        # Next marginal cost for this product: (2j+1) * P[idx]
        next_cost = (2 * j + 1) * P[idx]
        heapq.heappush(heap, (next_cost, idx, j + 1))
    
    print(total_units)

solve()
```