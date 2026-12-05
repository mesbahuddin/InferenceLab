Looking at this problem, I need to efficiently insert numbers at specific positions in an array. A naive list insertion would be O(N²) which is too slow for N up to 5×10⁵.

**Key Insight:** I'll process in reverse. For each element i (from N down to 1), P_i tells me it should be the P_i-th element among the elements that come after it in the final array. Using a BIT (Fenwick tree), I can find the P_i-th available position efficiently.

**Algorithm:**
1. Mark all positions as "available" in a BIT
2. Process i from N to 1: find the P_i-th available position using BIT binary search, assign i to that position, mark it as "taken"
3. This correctly reconstructs the array because the last-inserted element's position isn't affected by earlier insertions

**Verification with Sample 1:** P = [1,1,2,1]
- i=4, P=1: 1st available position = 1 → A[1]=4
- i=3, P=2: 2nd available position = 3 → A[3]=3  
- i=2, P=1: 1st available position = 2 → A[2]=2
- i=1, P=1: 1st available position = 4 → A[4]=1
- Result: 4 2 3 1 ✓

Time complexity: O(N log N)

```python
import sys

def solve():
    input = sys.stdin.readline
    N = int(input())
    P = list(map(int, input().split()))
    
    # BIT for counting available (unset) positions
    tree = [0] * (N + 1)
    
    def update(i, val):
        while i <= N:
            tree[i] += val
            i += i & (-i)
    
    def query(i):
        s = 0
        while i > 0:
            s += tree[i]
            i -= i & (-i)
        return s
    
    # Initialize BIT with all positions available (value 1)
    for i in range(1, N + 1):
        update(i, 1)
    
    A = [0] * (N + 1)
    
    # Process from last element to first
    for i in range(N, 0, -1):
        p = P[i - 1]
        # Binary search on BIT to find the p-th available position
        pos = 0
        k = 1
        while k <= N:
            k <<= 1
        k >>= 1
        while k > 0:
            if pos + k <= N and tree[pos + k] < p:
                p -= tree[pos + k]
                pos += k
            k >>= 1
        # pos + 1 is the actual position
        A[pos + 1] = i
        # Mark position as taken
        update(pos + 1, -1)
    
    sys.stdout.write(' '.join(map(str, A[1:])) + '\n')

solve()
```