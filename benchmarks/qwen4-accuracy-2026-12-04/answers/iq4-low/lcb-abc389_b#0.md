<thinking>
Simple: compute factorials until equal.
</thinking>

```python
import sys

def main():
    x = int(sys.stdin.readline().strip())
    n = 1
    f = 1
    while f < x:
        n += 1
        f *= n
    print(n)

main()
```