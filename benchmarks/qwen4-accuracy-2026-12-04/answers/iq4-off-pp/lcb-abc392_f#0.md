Looking at this problem, I need to efficiently insert numbers at specific positions in an array. A naive list insertion would be O(N²), so I need a better approach.

**Key Insight:** Process in reverse. The last inserted element (N) is always at position P_N in the final array - that's fixed. Then remove it, find where N-1 lands, etc. This gives positions from back to front.

I use a Fenwick tree (Binary Indexed Tree) for O(log N) operations:
1. Initialize all positions as "occupied" (value 1)
2. For each i from N down to 1: query the prefix sum up to P_i to find which occupied slot is the P_i-th one, place i there, then mark that position as empty

```python
import sys

def main():
    input = sys.stdin.readline
    N = int(input())
    P = list(map(int, input().split()))
    
    # Fenwick tree for range sum queries
    bit = [0] * (N + 1)
    
    def update(i, val):
        while i <= N:
            bit[i] += val
            i += i & (-i)
    
    def query(i):
        s = 0
        while i > 0:
            s += bit[i]
            i -= i & (-i)
        return s
    
    # Initialize all positions as occupied (1)
    for i in range(1, N + 1):
        update(i, 1)
    
    result = [0] * (N + 1)
    
    for i in range(N, 0, -1):
        p = P[i - 1]
        # Binary search: find the position where prefix sum equals p
        lo, hi = 1, N
        while lo < hi:
            mid = (lo + hi) // 2
            if query(mid) >= p:
                hi = mid
            else:
                lo = mid + 1
        result[lo] = i
        update(lo, -1)
    
    print(' '.join(map(str, result[1:])))

main()
```