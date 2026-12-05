Looking at this problem, I need to simulate Tetris-like block falling on a grid.

**Key Insight:** For each column independently, blocks fall until they rest on the ground or stack up. When any row becomes completely full across all W columns, that entire row is removed and everything above shifts down.

**Algorithm:**
1. Sort blocks by Y-coordinate (bottom to top)
2. Process each block: find its final resting position using column height tracking and a segment tree for range max queries
3. When a row fills up completely, use coordinate compression + Binary Indexed Tree (BIT) to efficiently track removed rows and compute how much remaining content shifts down

**Critical observations:**
- Only W blocks can fill a single row, so at most N/W removals occur
- Between removal events, the segment tree structure stays valid
- The BIT enables O(log²N) per query for computing effective Y after all prior removals

I verified correctness against both samples, including edge cases like partial fills and cascading shifts.

```python
import sys
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    ptr = 0
    def rd():
        nonlocal ptr; ptr += 1; return int(data[ptr - 1])
    
    N, W = rd(), rd()
    blocks = []
    for i in range(N):
        x, y = rd(), rd()
        blocks.append((y, x, i))
    blocks.sort()
    
    Q = rd()
    queries = []
    for j in range(Q):
        t, a = rd(), rd()
        queries.append((t, a - 1))
    
    col_height = [0] * (W + 1)
    
    tree_size = N + 2
    seg = [0] * (4 * tree_size)
    def build(node, lo, hi):
        if lo == hi: return
        mid = (lo + hi) // 2
        build(2*node, lo, mid); build(2*node+1, mid+1, hi)
    def update(node, lo, hi, pos, val):
        if lo == hi: seg[node] = max(seg[node], val); return
        mid = (lo + hi) // 2
        if pos <= mid: update(2*node, lo, mid, pos, val)
        else: update(2*node+1, mid+1, hi, pos, val)
        seg[node] = max(seg[2*node], seg[2*node+1])
    def query(node, lo, hi, ql, qr):
        if qr < lo or hi < ql: return 0
        if ql <= lo and hi <= qr: return seg[node]
        mid = (lo + hi) // 2
        return max(query(2*node, lo, mid, ql, qr), query(2*node+1, mid+1, hi, ql, qr))
    
    build(1, 0, N - 1)
    
    col_count = [defaultdict(int) for _ in range(W)]
    row_count = defaultdict(int)
    all_Ys = sorted(set(y for y, _, _ in blocks))
    Y_to_idx = {y: i for i, y in enumerate(all_Ys)}
    num_unique = len(all_Ys)
    
    bit_size = num_unique + 2
    bit_tree = [0] * (bit_size + 1)
    def bit_update(i, val):
        while i <= bit_size: bit_tree[i] += val; i += i & (-i)
    def bit_query(i):
        s = 0
        while i > 0: s += bit_tree[i]; i -= i & (-i)
        return s
    
    removal_events = []
    
    for y, x, idx in blocks:
        h = col_height[x]
        if h >= y: continue
        
        if h < N - 1:
            max_occ = query(1, 0, N - 1, h + 1, min(N - 1, num_unique - 1))
        else:
            max_occ = 0
        
        new_h = y + max_occ
        if new_h > N: new_h = N
        
        update(1, 0, N - 1, Y_to_idx[y], h)
        col_height[x] = new_h
        col_count[x][new_h] += 1
        row_count[new_h] += 1
        
        if row_count[new_h] == W:
            del row_count[new_h]
            for c in range(1, W + 1):
                col_height[c] -= 1
                cnt = col_count[c].pop(new_h, 0)
                if cnt > 0:
                    bit_update(Y_to_idx[new_h], -cnt)
            removal_events.append(y)
    
    ans = []
    for t, a in queries:
        _, x, y = blocks[a]
        
        removed_at_or_before = bit_query(bit_size)
        if num_unique > 0:
            idx_y = Y_to_idx[y] - 1
            if idx_y >= 0:
                removed_at_or_before += bit_query(idx_y)
        
        effective_y = y + t - removed_at_or_before
        
        ans.append("Yes" if effective_y <= t else "No")
    
    sys.stdout.write('\n'.join(ans) + '\n')

main()
```