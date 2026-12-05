<thinking>
Simple: compute suffix distinct counts, iterate.

Let distinct[i] = number of distinct in A[i..N-1] computed by scanning from right. Then prefix distinct as we go.

Code:

import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    suf = [0]*(n+1)
    seen = [False]*(n+2)
    cnt = 0
    for i in range(n-1, -1, -1):
        if not seen[A[i]]:
            seen[A[i]] = True
            cnt += 1
        suf[i] = cnt
    seen = [False]*(n+2)
    cnt = 0
    ans = 0
    for i in range(n-1):
        if not seen[A[i]]:
            seen[A[i]] = True
            cnt += 1
        v = cnt + suf[i+1]
        if v > ans: ans = v
    print(ans)
main()

That's fine.
</thinking>

## Approach

For each split position `i` (between index `i` and `i+1`), we need:
- distinct count in prefix `A[0..i]`
- distinct count in suffix `A[i+1..n-1]`

**Steps:**
1. Scan from right to left, marking seen values, recording `suf[i]` = distinct count in `A[i..n-1]`.
2. Scan from left to right maintaining prefix distinct count incrementally, and at each split point compute `prefix_cnt + suf[i+1]`, tracking the maximum.

This runs in O(N) time with an array of booleans indexed by value (values are bounded by N), which easily handles N = 3×10⁵.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))

    # suffix distinct counts
    suf = [0] * (n + 1)
    seen = bytearray(n + 2)
    cnt = 0
    for i in range(n - 1, -1, -1):
        v = A[i]
        if not seen[v]:
            seen[v] = 1
            cnt += 1
        suf[i] = cnt

    # prefix distinct counts + combine
    seen = bytearray(n + 2)
    cnt = 0
    ans = 0
    for i in range(n - 1):
        v = A[i]
        if not seen[v]:
            seen[v] = 1
            cnt += 1
        total = cnt + suf[i + 1]
        if total > ans:
            ans = total

    sys.stdout.write(str(ans) + "\n")

main()
```