<thinking>
Simple counting problem.

Read N, list A. Count occurrences. For each i where count[A[i]] == 1, track max A, print label. Else -1.

Note: sample 1 says labels 4,7,8,9 with integers 7,4,5,8 — wait label 4 has 7, label 7 has 4, label 8 has 5, label 9 has 8. Max is 8 → label 9. Correct.
</thinking>

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    cnt = Counter(a)
    best_val = -1
    best_label = -1
    for i in range(n):
        v = a[i]
        if cnt[v] == 1:
            if v > best_val:
                best_val = v
                best_label = i + 1
    print(best_label)

main()
```