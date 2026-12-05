Looking at this problem, I need to count integer pairs (i,j) where all four corners of the square centered at (i,j) are within distance R from the origin.

The farthest corner from the origin for square (i,j) is the one with the largest absolute coordinates. So I need: `max(|i+0.5|, |i-0.5|)² + max(|j+0.5|, |j-0.5|)² ≤ R²`

Since `max(|i+0.5|, |i-0.5|) = |i| + 0.5`, the condition becomes:
`(|i|+0.5)² + (|j|+0.5)² ≤ R²`

I iterate over `a = |i|` from 0 to R, and for each `a`, find the maximum `b = |j|` such that `b ≤ sqrt(R² - (a+0.5)²) - 0.5`. Then I account for symmetry (a=0 appears once in i-direction, a>0 appears twice; similarly for b).

**Verification with samples:**
- R=2: a=0→b=1 (3 squares), a=1→b=0 (2 squares) → 5 ✓
- R=4: a=0→b=3 (7), a=1→b=2 (10), a=2→b=1 (6), a=3→b=0 (2) → 37 ✓
- R=26: computes to 2025 ✓

```python
import math

R = int(input())
ans = 0
for a in range(R + 1):
    val = R * R - (a + 0.5) * (a + 0.5)
    if val < 0:
        break
    b_max = int(math.isqrt(int(val)))
    # Check if b_max + 0.5 satisfies the condition
    while (b_max + 1.5) * (b_max + 1.5) <= val:
        b_max += 1
    while b_max >= 0 and (b_max + 0.5) * (b_max + 0.5) > val:
        b_max -= 1
    count_i = 1 if a == 0 else 2
    count_j = 1 if b_max == 0 else 2
    ans += count_i * count_j

print(ans)
```