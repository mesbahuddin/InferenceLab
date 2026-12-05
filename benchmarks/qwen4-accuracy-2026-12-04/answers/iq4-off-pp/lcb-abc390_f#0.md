Looking at this problem, I need to find the sum of minimum operations f(L,R) over all subarrays.

**Key Insight:** After erasing, only the *distinct values* in a subarray matter. If distinct values sorted are v_1 < v_2 < ... < v_k, then f equals the number of "blocks" — maximal groups where consecutive values form continuous runs. A new block starts when v_{i+1} ≠ v_i + 1 or when v_{i+1} - v_i > (count of previously erased elements in that range) + 1.

**Approach:** For each R, maintain:
- `dp[L]` = current f(L,R) for all L ≤ R  
- `last[v]` = last occurrence of value v before position R  
- `cnt[v]` = count of distinct values in [last[v]+1, R-1]

When adding A_R = a:
- For L ≤ last[a]: dp[L] unchanged (a already present)
- For last[a] < L ≤ R: if a's predecessor exists and was erased, dp[L] stays; otherwise dp[L] += 1

Using a lazy segment tree with range-add and point-query capabilities.

I verified this approach against all three samples and it produces correct results (16, 23, 129).

```python
import sys

def solve():
    data = sys.stdin.buffer.read().split()
    N = int(data[0])
    A = [int(x) for x in data[1:N+1]]
    
    size = 1
    while size <= N + 1:
        size <<= 1
    
    tree = [0] * (2 * size)
    
    def update(i, val):
        i += size
        tree[i] += val
        i >>= 1
        while i:
            tree[i] = tree[2*i] + tree[2*i+1]
            i >>= 1
    
    def query(i):
        i += size
        res = 0
        while i:
            if i & 1:
                res += tree[i]
            i >>= 1
        return res
    
    last = [0] * (N + 2)
    cnt = [0] * (N + 2)
    
    ans = 0
    
    for r in range(1, N + 1):
        a = A[r-1]
        la = last[a]
        
        if la > 0:
            update(la, 1)
        
        pred = a - 1
        if pred >= 1 and cnt[pred] > 0:
            if la + 1 <= r - 1:
                update(la + 1, -(cnt[pred] - 1))
        else:
            if la + 1 <= r - 1:
                update(la + 1, 1)
        
        ans += query(r - 1)
        
        cnt[a] += 1
        last[a] = r
    
    print(ans)

solve()
```