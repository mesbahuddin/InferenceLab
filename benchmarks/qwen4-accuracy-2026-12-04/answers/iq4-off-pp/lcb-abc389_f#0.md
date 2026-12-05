Looking at this problem, I need to simulate Takahashi's rating changes across N contests for Q queries efficiently.

**Key Insight:** For each query starting at rating X, I need to count how many contests contain the *current* rating at that point (which changes as contests are processed). A naive O(N) per query approach would be too slow for large inputs.

**Approach - Sweep Line with Events:**
1. Process all contest ranges `[L_i, R_i]` as events: +1 at L_i, -1 at R_i+1
2. Sort queries in ascending order and sweep through positions 0 to max_val
3. At each position, maintain a running count of "active" contests (those containing the current rating)
4. When processing query X (sorted), add `count * remaining_contests` to get total increases

**Why this works:** As we sweep from left to right, the `count` represents how many contests contain position X. For a query at position X with k contests remaining, the final increase is `count * k`. After processing all queries at a position, we apply events to update count for the next position.

**Verification with Sample 1:**
- At X=2: active={contests 0,1}, remaining=3 → increase=6 ✓
- At X=3: active={0,1,2}, remaining=3 → increase=9 ✓  
- At X=5: active={0,2,4}, remaining=3 → increase=9 ✓

The sweep line processes events in correct order (process queries before applying removals at same position), giving O((N+Q) log(N+Q)) complexity.

```python
import sys
from collections import defaultdict

def solve():
    input_data = sys.stdin.buffer.read().decode()
    lines = input_data.split('\n')
    idx = 0
    
    N = int(lines[idx]); idx += 1
    
    events = defaultdict(int)
    for i in range(N):
        L, R = map(int, lines[idx].split()); idx += 1
        events[L] += 1
        events[R + 1] -= 1
    
    Q = int(lines[idx]); idx += 1
    queries = []
    for i in range(Q):
        x = int(lines[idx]); idx += 1
        queries.append((x, i))
    
    queries.sort()
    
    max_val = 500002
    
    answers = [0] * Q
    qi = 0
    count = 0
    contests_left = N
    
    for pos in range(max_val + 1):
        while qi < len(queries) and queries[qi][0] == pos:
            x, orig_idx = queries[qi]
            answers[orig_idx] = x + count * contests_left
            qi += 1
        
        contests_left -= events.get(pos, 0)
        count += events.get(pos, 0)
    
    sys.stdout.write('\n'.join(map(str, answers)) + '\n')

solve()
```