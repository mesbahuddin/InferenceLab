<thinking>
Simple: try all adjacent swaps, check if sorted.

Note: exactly one operation, so must perform a swap (even identical result... swapping adjacent distinct elements always changes). Just check if any adjacent swap results in sorted.

Edge: if A already sorted, no swap can sort it (since all distinct), so answer No — handled automatically.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    a = list(map(int, data[:5]))
    for i in range(4):
        b = a[:]
        b[i], b[i+1] = b[i+1], b[i]
        if b == [1, 2, 3, 4, 5]:
            print("Yes")
            return
    print("No")

main()
```