<thinking>
Simple: try all adjacent swaps, check if sorted.

Note: exactly one operation, so must perform one swap. Just brute force.
</thinking>

```python
import sys

def main():
    a = list(map(int, sys.stdin.read().split()))
    for i in range(4):
        b = a[:]
        b[i], b[i+1] = b[i+1], b[i]
        if b == [1, 2, 3, 4, 5]:
            print("Yes")
            return
    print("No")

main()
```