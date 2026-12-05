<thinking>
Simple counting problem.

Read N, list A. Count occurrences. For each i, if count[A[i]] == 1, candidate A[i]. Find max, print index+1. If none, -1.

Note: if ties in value... but if count is 1, values are distinct, so no ties.

Output label.
</thinking>

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    cnt = Counter(a)
    best = -1
    best_label = -1
    for i, v in enumerate(a):
        if cnt[v] == 1 and v > best:
            best = v
            best_label = i + 1
    print(best_label)

main()
```