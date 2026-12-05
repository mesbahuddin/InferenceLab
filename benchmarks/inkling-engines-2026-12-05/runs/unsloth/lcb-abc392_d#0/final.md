Both samples pass. The solution computes each die's face-value frequency map and evaluates every pair's match probability `sum_v (count_i(v) * count_j(v)) / (K_i * K_j)`, taking the maximum. Complexity is O(N² · min dict size), well within limits.

`solution.py`:
```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    ...
```

Output matches the expected files (`0.333333333333333`, `0.666666666666667`).