<thinking>
Simple loop.

X up to 3e18, 20! = 2432902008176640000, 21! is larger than 3e18.

Read X, iterate n from 1 upward, compute factorial until equal.
</thinking>

```python
import sys
import math

def main():
    x = int(sys.stdin.readline().strip())
    f = 1
    n = 0
    while f < x:
        n += 1
        f *= n
    print(n)

main()
```