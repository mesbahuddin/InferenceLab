<thinking>
Simple: min distance between equal values.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = data[1:1+n]
    last = {}
    ans = -1
    for i, v in enumerate(a):
        if v in last:
            d = i - last[v] + 1
            if ans == -1 or d < ans:
                ans = d
        last[v] = i
    print(ans)

main()
```