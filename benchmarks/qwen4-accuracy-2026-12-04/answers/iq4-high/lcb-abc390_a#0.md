<thinking>
Simple: try all adjacent swaps, check if result is sorted.

Note sample 3: already sorted, no swap yields sorted (swapping makes it unsorted), so "No". Correct.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    a = list(map(int, data[:5]))
    for i in range(4):
        b = a[:]
        b[i], b[i+1] = b[i+1], b[i]
        if b == sorted(b):
            print("Yes")
            return
    print("No")

main()
```