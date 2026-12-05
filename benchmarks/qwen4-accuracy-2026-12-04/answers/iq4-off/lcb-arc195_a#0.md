Looking at this problem, I need to count the number of ways B can be formed as a subsequence of A, and check if that count is ≥ 2.

**Approach:** Dynamic programming where `dp[j]` = number of ways to match `B[0:j]` using elements of A processed so far. For each element in A, I update dp values from right to left (to avoid using the same A element twice).

**Optimization:** I only need to know if the count reaches 2, so I can cap values at 2 and early-exit when the answer is found.

**Key insight:** When processing element `a` from A, for each position `j` where `B[j] == a`, we add `dp[j]` (ways to match prefix before j) to `dp[j+1]`. Processing right-to-left prevents using the same A element for multiple B positions.

Let me verify with examples:
- Example 1: A=[1,2,1,2], B=[1,2] → dp reaches dp[2]=3 ≥ 2 → "Yes" ✓
- Example 2: A=[1,2,1], B=[1,2] → dp[2]=1 < 2 → "No" ✓  
- Example 3: A=[1,1,2], B=[2,1] → dp[2]=0 → "No" ✓

```python
import sys
from collections import defaultdict

def solve():
    input_data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(input_data[idx]); idx += 1
    M = int(input_data[idx]); idx += 1
    
    A = [int(input_data[idx + i]) for i in range(N)]
    idx += N
    B = [int(input_data[idx + i]) for i in range(M)]
    idx += M
    
    # Group positions by value in B
    pos_map = defaultdict(list)
    for j in range(M):
        pos_map[B[j]].append(j)
    
    # dp[j] = number of ways to match B[0:j] using processed elements of A
    dp = [0] * (M + 1)
    dp[0] = 1
    
    for a in A:
        if a not in pos_map:
            continue
        # Process positions from right to left to avoid using same A element twice
        for j in reversed(pos_map[a]):
            if dp[j] > 0:
                dp[j + 1] += dp[j]
                if dp[j + 1] >= 2:
                    print("Yes")
                    return
                if dp[j + 1] > 2:
                    dp[j + 1] = 2
    
    print("Yes" if dp[M] >= 2 else "No")

solve()
```