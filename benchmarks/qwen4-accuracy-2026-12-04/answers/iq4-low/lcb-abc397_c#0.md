<thinking>
Simple prefix/suffix distinct counts.
</thinking>

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))

    # prefix distinct counts
    pre = [0] * (n + 1)  # pre[i] = distinct count in a[0:i]
    seen = bytearray(n + 1)
    cnt = 0
    for i in range(n):
        if not seen[a[i]]:
            seen[a[i]] = 1
            cnt += 1
        pre[i + 1] = cnt

    suf = [0] * (n + 1)  # suf[i] = distinct count in a[i:n]
    seen2 = bytearray(n + 1)
    cnt = 0
    for i in range(n - 1, -1, -1):
        if not seen2[a[i]]:
            seen2[a[i]] = 1
            cnt += 1
        suf[i] = cnt

    best = 0
    for i in range(1, n):
        v = pre[i] + suf[i]
        if v > best:
            best = v
    print(best)

main()
```