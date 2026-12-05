<thinking>
Simple: compute distinct count in prefix incrementally and suffix, take max of sum.

Approach: compute suffix distinct counts array suf[i] = distinct count of A[i..N-1]. Then iterate prefix adding elements, tracking seen set.

Read input fast.

Let me write:

import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    suf = [0]*(n+1)
    seen = [False]*(n+1)  # values 1..n
    cnt = 0
    suf_arr = [0]*n
    for i in range(n-1, -1, -1):
        v = a[i]
        if not seen[v]:
            seen[v] = True
            cnt += 1
        suf_arr[i] = cnt
    seen = [False]*(n+1)
    cnt = 0
    best = 0
    for i in range(n-1):
        v = a[i]
        if not seen[v]:
            seen[v] = True
            cnt += 1
        val = cnt + suf_arr[i+1]
        if val > best: best = val
    print(best)
main()

That's fine for 3e5.
</thinking>

## Approach

1. Compute `suf[i]` = number of distinct integers in `A[i..N-1]` by scanning from the right with a "seen" boolean array (values are in range `1..N`).
2. Scan from the left maintaining the distinct count of the prefix `A[0..i]` with another "seen" array.
3. For each split position `i` (meaning left = `A[0..i]`, right = `A[i+1..N-1]`), the answer candidate is `prefix_cnt + suf[i+1]`. Take the maximum.

This is O(N) time and O(N) memory.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1 + n]
    # convert to ints
    a = [int(x) for x in a]

    # suffix distinct counts: suf[i] = distinct in a[i..n-1]
    suf = [0] * (n + 1)
    seen = bytearray(n + 2)
    cnt = 0
    for i in range(n - 1, -1, -1):
        v = a[i]
        if not seen[v]:
            seen[v] = 1
            cnt += 1
        suf[i] = cnt

    seen = bytearray(n + 2)
    cnt = 0
    best = 0
    for i in range(n - 1):
        v = a[i]
        if not seen[v]:
            seen[v] = 1
            cnt += 1
        val = cnt + suf[i + 1]
        if val > best:
            best = val

    sys.stdout.write(str(best) + "\n")

main()
```