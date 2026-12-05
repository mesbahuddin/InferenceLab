<thinking>
If N is odd, put one '=' in the middle: '-'*((N-1)//2) + '=' + '-'*((N-1)//2). If N is even, put '==' in the middle.
</thinking>

```python
import sys

def main():
    n = int(sys.stdin.read().split()[0])
    if n % 2 == 1:
        k = (n - 1) // 2
        print('-' * k + '=' + '-' * k)
    else:
        k = (n - 2) // 2
        print('-' * k + '==' + '-' * k)

main()
```