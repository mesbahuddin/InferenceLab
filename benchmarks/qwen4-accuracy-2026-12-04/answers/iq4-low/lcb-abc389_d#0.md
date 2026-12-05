<thinking>
Count integer pairs (i,j) with (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2.

By symmetry: for i >= 0, j >= 0 in first quadrant counts... Let's compute: total = 4*(count of i>0, j>0) + ... easier: iterate over i from -(R-1) to R-1 (since |i|+0.5 <= R means |i| <= R-1... actually (|i|+0.5)^2 <= R^2 → |i| <= R - 0.5 → |i| <= R-1 since integer, for R>=1... R=1: |i| <= 0.5 → i=0). Compute max j: (|j|+0.5)^2 <= R^2 - (|i|+0.5)^2. Let a = i+0.5 (absolute). rem = R^2 - a^2. max |j| = largest integer m with (m+0.5)^2 <= rem. Count of j values with |j| <= m is 2m+1.

Sum over i.

Use isqrt. m = floor(sqrt(rem) - 0.5). Compute s = isqrt(4*rem) → since (m+0.5)^2 <= rem ↔ (2m+1)^2 <= 4rem. So largest 2m+1 odd... find largest k = 2m+1 with k^2 <= 4rem, k odd. Then m = (k-1)/2.

Total loop up to 2*(R-1)+1 ~ 2e6 iterations, fine.

Let me compute for each i from 0 to R-1 (absolute), weight w = 1 if i==0 else 2, and multiply count.

Answer = sum_{i=0}^{R-1} w_i * (2*m_i+1) where m_i largest m with (m+0.5)^2 <= R^2 - (i+0.5)^2.

Check R=2: i=0: rem=4-0.25=3.75, need (m+.5)^2<=3.75 → m=1 (1.5^2=2.25<=3.75, 2.5^2=6.25>3.75) → count 3. i=1: rem=4-2.25=1.75 → m=0 (0.5^2=0.25<=1.75, 1.5^2=2.25>1.75) → count 1, weight 2 → 2. Total 3+2=5. ✓

R=4: i=0: rem=15.75 → m: 3.5^2=12.25<=15.75, 4.5^2=20.25> → m=3 → 7. i=1: rem=15.75-2.25=13.5 → m=3 (12.25<=13.5) → 7, weight2 →14. i=2: rem=15.75-6.25=9.5 → m=2 (6.25<=9.5, 2.5^2... 6.25 <=9.5 yes; 3.5^2=12.25>9.5) → 5, weight2 →10. i=3: rem=15.75-12.25=3.5 → m=1 (2.25<=3.5) → 3, weight2→6. Total 7+14+10+6=37 ✓

Implement with integer arithmetic: 4*rem = 4R^2 - (2i+1)^2. k = isqrt(4rem); largest odd k' <= k... actually we need largest odd number k' with k'^2 <= 4rem, equivalently m = largest integer with (2m+1)^2 <= 4rem. m = isqrt(4*rem - ...) hmm. Let's just: k = isqrt(4rem); if k even: k -= 1 (since k odd needed; if k even, k-1 odd and (k-1)^2 < k^2 <= 4rem). Wait if k even, is k-1 valid? (k-1)^2 < k^2 <= 4rem yes. Then m = (k-1)//2. Count = 2m+1 = k. So count = k where k is largest odd integer with k^2 <= 4rem.

Check: R=2,i=0: 4rem=15, isqrt=3, odd → count 3 ✓. i=1: 4rem=7, isqrt=2, even→1 → count 1 ✓.

Sum. Use loop with isqrt from math — 2e6 calls is okay (~1-2 sec maybe). Could speed up but fine.

Actually could avoid loop over negative i. Already done with weights.

Let's write.
</thinking>

**Solution approach**

A square with integer cell index `(i, j)` is fully inside the circle iff its farthest corner `(±(i+0.5), ±(j+0.5))` satisfies

```
(|i| + 0.5)² + (|j| + 0.5)² ≤ R²
```

So for each `|i| = a` (with `a ≤ R-1`, since otherwise nothing fits), the allowed `|j|` values are those with `(j+0.5)² ≤ R² − (a+0.5)²`. Multiplying by 4 to stay in integers: we need the largest **odd** integer `k` with `k² ≤ 4R² − (2a+1)²`; the number of valid `j` values is exactly `k` (i.e. `|j| ≤ (k−1)/2`).

Each `a = 0` counts once, each `a ≥ 1` counts twice (for `+i` and `−i`).

Verification with R = 4: a=0 → 7, a=1 → 2·7=14, a=2 → 2·5=10, a=3 → 2·3=6, total 37 ✔

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    R2_4 = 4 * R * R
    total = 0
    for a in range(0, R):
        t = R2_4 - (2 * a + 1) * (2 * a + 1)
        if t < 1:
            break
        k = isqrt(t)
        if k % 2 == 0:
            k -= 1
        if k < 1:
            continue
        total += k * (1 if a == 0 else 2)
    print(total)

main()
```