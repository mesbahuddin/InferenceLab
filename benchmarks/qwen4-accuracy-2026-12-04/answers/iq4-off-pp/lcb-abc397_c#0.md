Looking at this problem, I need to find the optimal split point that maximizes the sum of distinct integers in both halves.

**Approach:**
1. Precompute the number of distinct elements in the suffix starting at each position
2. Sweep a split point from left to right, maintaining the count of distinct elements in the prefix using a frequency array
3. Track the maximum sum at each valid split point

```python
import sys
input = sys.stdin.readline

def solve():
    N = int(input())
    A = list(map(int, input().split()))
    
    # suffix_distinct[i] = number of distinct elements in A[i..N-1]
    suffix_distinct = [0] * (N + 1)
    freq_right = [0] * (N + 2)
    for i in range(N - 1, -1, -1):
        if freq_right[A[i]] == 0:
            suffix_distinct[i] = suffix_distinct[i + 1] + 1
        else:
            suffix_distinct[i] = suffix_distinct[i + 1]
        freq_right[A[i]] += 1
    
    # Sweep split point i (left part is A[0..i-1], right part is A[i..N-1])
    freq_left = [0] * (N + 2)
    left_count = 0
    ans = 0
    
    for i in range(1, N):  # split at position i means left has elements 0..i-1
        v = A[i - 1]
        if freq_left[v] == 0:
            left_count += 1
        freq_left[v] += 1
        
        total = left_count + suffix_distinct[i]
        if total > ans:
            ans = total
    
    print(ans)

solve()
```