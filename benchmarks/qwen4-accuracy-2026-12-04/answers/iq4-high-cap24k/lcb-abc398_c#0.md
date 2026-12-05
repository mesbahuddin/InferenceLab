<thinking>
Simple counting.

Read N, list A. Count occurrences. Find max A_i with count 1, print index+1.
</thinking>

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    cnt = Counter(a)
    best_val = -1
    best_idx = -1
    for i, v in enumerate(a):
        if cnt[v] == 1 and v > best_val:
            best_val = v
            best_idx = i + 1
    print(best_idx)

main()
```