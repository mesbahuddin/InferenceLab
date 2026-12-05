<thinking>
Simple counting.

Wait sample 1: answer 9? persons with unique: 4 (7), 7 (4), 8 (5), 9 (8). Largest integer is 8 at label 9. Yes.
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