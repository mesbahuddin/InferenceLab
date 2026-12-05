<thinking>
Simple counting problem.

Read N, list A. Count occurrences. For each i where count[A[i]]==1, track max.

Handle -1 case.
</thinking>

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    cnt = Counter(a)
    best = -1
    best_idx = -1
    for i, v in enumerate(a):
        if cnt[v] == 1 and v > best:
            best = v
            best_idx = i + 1
    print(best_idx)

main()
```