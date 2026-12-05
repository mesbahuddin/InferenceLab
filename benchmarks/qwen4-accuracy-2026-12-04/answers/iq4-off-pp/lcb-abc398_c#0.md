```python
from collections import Counter

N = int(input())
A = list(map(int, input().split()))
cnt = Counter(A)
best_val = -1
best_label = -1
for i in range(N):
    if cnt[A[i]] == 1 and A[i] > best_val:
        best_val = A[i]
        best_label = i + 1
print(best_label)
```