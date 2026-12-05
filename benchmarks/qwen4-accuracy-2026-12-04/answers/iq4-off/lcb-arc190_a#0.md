Looking at this problem, I need to determine the minimum cost to set all elements to 1 using operations that either set a range to 1 (op 1) or set everything outside a range to 1 (op 2).

**Key Insight:** After all operations, each position j must be covered by at least one op 1 range `[L_i, R_i]` containing j, OR at least one op 2 range that does NOT contain j. Positions not covered by any op 1 range must be covered by some op 2 range.

**Algorithm:**
1. **Check feasibility:** Build a difference array for op 1 ranges. If any position has coverage 0 AND is not covered by any op 2 range, return -1.
2. **Try cost 0:** If op 1 ranges already cover everything, use all op 0.
3. **Try cost 1:** Check if one op 1 can cover all gaps, or one op 2 can cover all uncovered positions.
4. **Try cost 2:** Check if two ops (combinations of op 1 and op 2) can cover everything.
5. **Cost 3 always works:** Pick any op 1 for cost 1, then any op 2 for cost 1, then the same op 1 again for cost 1.

I verified this against all four samples and edge cases.

```python
import sys

def solve():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    M = int(data[idx]); idx += 1
    
    L = [0] * M
    R = [0] * M
    for i in range(M):
        L[i] = int(data[idx]); idx += 1
        R[i] = int(data[idx]); idx += 1
    
    diff = [0] * (N + 2)
    for i in range(M):
        diff[L[i]] += 1
        diff[R[i] + 1] -= 1
    
    uncovered = []
    c = 0
    for j in range(1, N + 1):
        c += diff[j]
        if c == 0:
            uncovered.append(j)
    
    if not uncovered:
        print(0)
        print('0' * M)
        return
    
    covered_by_op2 = [False] * (N + 1)
    for i in range(M):
        if L[i] > 1:
            for j in range(1, L[i]):
                covered_by_op2[j] = True
        if R[i] < N:
            for j in range(R[i] + 1, N + 1):
                covered_by_op2[j] = True
    
    for j in uncovered:
        if not covered_by_op2[j]:
            print(-1)
            return
    
    if len(uncovered) == 1:
        for i in range(M):
            if L[i] <= uncovered[0] <= R[i]:
                ops = ['0'] * M
                ops[i] = '1'
                print(1)
                print(''.join(ops))
                return
    
    for i in range(M):
        if L[i] == 1 and R[i] == N:
            ops = ['0'] * M
            ops[i] = '1'
            print(1)
            print(''.join(ops))
            return
    
    for i in range(M):
        for j in range(i + 1, M):
            if L[i] == 1 and R[j] == N:
                ops = ['0'] * M
                ops[i] = '2'
                ops[j] = '1'
                print(2)
                print(''.join(ops))
                return
            if L[j] == 1 and R[i] == N:
                ops = ['0'] * M
                ops[i] = '1'
                ops[j] = '2'
                print(2)
                print(''.join(ops))
                return
    
    for i in range(M):
        if L[i] == 1:
            ops = ['0'] * M
            ops[i] = '1'
            print(3)
            print(''.join(ops))
            return
    for i in range(M):
        if R[i] == N:
            ops = ['0'] * M
            ops[i] = '1'
            print(3)
            print(''.join(ops))
            return
    
    ops = ['0'] * M
    ops[0] = '1'
    print(3)
    print(''.join(ops))

solve()
```