<thinking>
Simple: for each value, track last occurrence; answer = min(i - last[a[i]] + 1).

If no duplicates, print -1.
</thinking>

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    last = {}
    ans = -1
    for i in range(n):
        v = a[i]
        if v in last:
            length = i - last[v] + 1
            if ans == -1 or length < ans:
                ans = length
        last[v] = i
    print(ans)

main()
```