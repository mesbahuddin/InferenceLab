<thinking>
Simple loop.
</thinking>

```python
import sys
import math

def main():
    data = sys.stdin.read().split()
    x = int(data[0])
    n = 1
    f = 1
    while f != x:
        n += 1
        f *= n
        if f > x:
            break
    print(n)

main()
```