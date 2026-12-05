Looking at this problem, I need to count whether there are at least 2 subsequences of A matching B. I'll use dynamic programming where `dp[j]` represents the number of ways to form the prefix `B[0..j-1]` from elements of A processed so far.

**Approach:**
- Initialize `dp[0] = 1` (empty subsequence matches empty prefix)
- For each element in A, update dp values from right to left: if `A[i] == B[j-1]`, then `dp[j] += dp[j-1]`
- If any `dp[j] >= 2`, we have at least 2 matching subsequences

**Key insight:** Processing elements of A from right to left when updating prevents using the same A element twice for different positions in B.

Let me verify with samples:
- Sample 1: A=[1,2,1,2], B=[1,2] → dp[1]=3, dp[2]=3 ≥ 2 → "Yes" ✓
- Sample 2: A=[1,2,1], B=[1,2] → dp[1]=2, dp[2]=1 → max is 1 for dp[M] → "No" ✓  
- Sample 3: A=[1,1,2], B=[2,1] → dp[2]=0 → "No" ✓

I use early termination when count exceeds 1 for efficiency, and modular arithmetic to prevent overflow.

```python
import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(input_data[idx]); idx += 1
    M = int(input_data[idx]); idx += 1
    
    A = [int(input_data[idx + i]) for i in range(N)]; idx += N
    B = [int(input_data[idx + i]) for i in range(M)]; idx += M
    
    MOD = 10**9 + 7
    
    # Precompute positions of each value in B
    from collections import defaultdict
    b_positions = defaultdict(list)
    for j in range(M - 1, -1, -1):
        b_positions[B[j]].append(j)
    
    dp = [0] * (M + 1)
    dp[0] = 1
    
    for i in range(N):
        if A[i] not in b_positions:
            continue
        # Process positions from right to left to avoid using same element twice
        for j in b_positions[A[i]]:
            if dp[j] > 0:
                dp[j + 1] = (dp[j + 1] + dp[j]) % MOD
                if dp[M] >= 2:
                    print("Yes")
                    return
    
    print("Yes" if dp[M] >= 2 else "No")

solve()
```