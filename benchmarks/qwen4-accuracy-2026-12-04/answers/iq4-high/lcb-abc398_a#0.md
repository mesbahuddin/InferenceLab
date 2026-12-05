<thinking>
If N is odd: place one '=' in the middle: '-'*(N//2) + '=' + '-'*(N//2).
If N is even: place two '=' in middle: '-'*(N//2-1) + '==' + '-'*(N//2-1).

Edge case: N=1 → "=". N=2 → "==". Works.
</thinking>

```python
import sys

def main():
    n = int(sys.stdin.readline())
    if n % 2 == 1:
        h = n // 2
        print('-' * h + '=' + '-' * h)
    else:
        h = n // 2 - 1
        print('-' * h + '==' + '-' * h)

main()
```