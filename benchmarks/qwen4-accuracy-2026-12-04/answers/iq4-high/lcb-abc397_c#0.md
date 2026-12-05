<thinking>
Simple: compute prefix distinct counts and suffix distinct counts, take max.

Use arrays.

Read input fast.

prefix[i] = distinct count in A[0..i]. suffix[i] = distinct in A[i..N-1].

answer = max over i in 0..N-2 of prefix[i] + suffix[i+1].

Implement with lists.
</thinking>

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    # distinct counts
    prefix = [0] * n
    seen = [False] * (n + 2)
    cnt = 0
    for i in range(n):
        v = int(A[i])
        if not seen[v]:
            seen[v] = True
            cnt += 1
        prefix[i] = cnt
    suffix = [0] * n
    seen = [False] * (n + 2)
    cnt = 0
    for i in range(n - 1, -1, -1):
        v = int(A[i])
        if not seen[v]:
            seen[v] = True
            cnt += 1
        suffix[i] = cnt
    ans = 0
    for i in range(n - 1):
        s = prefix[i] + suffix[i + 1]
        if s > ans:
            ans = s
    print(ans)

main()
```