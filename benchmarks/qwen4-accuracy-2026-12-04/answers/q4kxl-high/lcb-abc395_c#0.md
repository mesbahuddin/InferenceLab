<thinking>
Simple: track last occurrence index, if A[i] seen before, answer = min(answer, i - last + 1).

Read input.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    last = {}
    ans = -1
    for i, v in enumerate(a):
        j = last.get(v)
        if j is not None:
            d = i - j + 1
            if ans == -1 or d < ans:
                ans = d
        last[v] = i
    print(ans)

main()
```