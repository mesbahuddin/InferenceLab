<thinking>
Simple: try all adjacent swaps, check if sorted.

Note sample 3: already sorted, swapping makes unsorted → No. Correct.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    A = list(map(int, data[:5]))
    for i in range(4):
        B = A[:]
        B[i], B[i+1] = B[i+1], B[i]
        if B == [1, 2, 3, 4, 5]:
            print("Yes")
            return
    print("No")

main()
```