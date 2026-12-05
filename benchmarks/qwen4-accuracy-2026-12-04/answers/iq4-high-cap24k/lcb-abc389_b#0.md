<thinking>
Simple loop.

X up to 3e18, 20! = 2432902008176640000 which is ~2.43e18, 21! is ~5.1e19. So loop until factorial >= X.
</thinking>

```python
import sys
import math

def main():
    data = sys.stdin.read().split()
    X = int(data[0])
    n = 1
    f = 1
    while f < X:
        n += 1
        f *= n
    print(n)

main()
```