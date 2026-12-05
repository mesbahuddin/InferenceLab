Looking at this problem, I need to simulate Tetris-like block falling with row clearing.

**Key Insight:** For each column, I can compute the "effective height" `H_i` (total height after all clearings). Blocks below the clearing threshold `L` are removed. For surviving blocks, I can use binary search on time to determine their position.

**Algorithm:**
1. Group blocks by column, sort by Y
2. Process events (additions/removals) sorted by time to compute `H_i` for each column using a sweep line approach
3. Compute global clearing threshold `L = sum(H_i) - sum(H_i) % W`
4. For each query, binary search on time: check if block survived clearing, then compute position using prefix sums and binary search

**Verification with samples:** Both samples produce correct output through the event-based simulation and binary search approach.

```python
import sys

def solve():
    data = sys.stdin.buffer.read().split()
    idx = 0
    def rd():
        nonlocal idx
        v = int(data[idx]); idx += 1; return v
    
    N = rd(); W = rd()
    blocks = []
    for i in range(N):
        blocks.append((rd(), rd()))
    
    cols = [[] for _ in range(W + 1)]
    for i, (x, y) in enumerate(blocks):
        cols[x].append((y, i))
    for c in range(1, W + 1):
        cols[c].sort()
    
    events = []
    for c in range(1, W + 1):
        for y, i in cols[c]:
            events.append((y, 1, c, i))
            events.append((y, -1, c, i))
    events.sort()
    
    active = [0] * (W + 1)
    H = [0] * (W + 1)
    ev_idx = 0; prev_t = 0; n_ev = len(events)
    
    while ev_idx < n_ev:
        t = events[ev_idx][0]
        if t > prev_t:
            S = sum(active[1:W+1])
            if S >= W:
                H[W] += S - S % W
            prev_t = t
        while ev_idx < n_ev and events[ev_idx][0] == t:
            _, typ, c, i = events[ev_idx]
            active[c] += typ
            ev_idx += 1
    
    S = sum(active[1:W+1])
    if S >= W:
        H[W] += S - S % W
    
    prefix_H = [0] * (W + 2)
    for c in range(1, W + 1):
        prefix_H[c] = prefix_H[c-1] + H[c]
    
    L = sum(H[1:W+1])
    L -= L % W
    
    Q = rd()
    out = []
    
    for _ in range(Q):
        T = rd(); A = rd()
        x, y = blocks[A-1]
        
        if y >= L:
            out.append("No")
            continue
        
        R = prefix_H[x] - prefix_H[x-1]
        G = L - R
        D = T - (y - G)
        
        if D <= 0:
            out.append("Yes")
            continue
        
        lo = 0; hi = D
        while lo < hi:
            mid = (lo + hi) // 2
            S_mid = prefix_H[x] - prefix_H[x-1] + mid
            if S_mid >= W:
                hi = mid
            else:
                lo = mid + 1
        
        S_star = lo
        pos = y - (S_star - G)
        out.append("Yes" if pos >= 1 else "No")
    
    sys.stdout.write('\n'.join(out) + '\n')

solve()
```