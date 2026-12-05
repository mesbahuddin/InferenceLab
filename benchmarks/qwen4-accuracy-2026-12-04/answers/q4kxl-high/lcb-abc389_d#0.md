<thinking>
We need count of integer pairs (i,j) with (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2.

Count = sum over i from -a to a of number of j satisfying (|j|+0.5)^2 <= R^2 - (|i|+0.5)^2.

For each |i| = k, count of j with |j| <= something. Let's compute: we need (|j|+0.5)^2 <= S where S = R^2 - (k+0.5)^2. So |j| <= sqrt(S) - 0.5. Let m = floor(sqrt(S) - 0.5). Number of j values: for |j| = 0 -> 1, |j| = t (t>=1) -> 2 each, so count = 1 + 2*m if m>=0 else 0.

Total = sum over k=0..K of (number of i with |i| = k) * (count of j).

Use integer arithmetic: need largest m such that (m+0.5)^2 <= S, i.e., (2m+1)^2 <= 4S where S = R^2 - (k+0.5)^2. Multiply: 4S = 4R^2 - (2k+1)^2. Condition: (2m+1)^2 <= 4R^2 - (2k+1)^2, i.e., (2m+1)^2 + (2k+1)^2 <= 4R^2 = (2R)^2. All integers. 

So let N = 2R. For k = 0.., count max m >=0 with (2m+1)^2 <= N^2 - (2k+1)^2. Use integer sqrt.

K: max k such that (2k+1)^2 <= N^2 - 1, i.e., 2k+1 <= sqrt(N^2-1).

R up to 1e6, so K up to ~1e6, loop fine.

Compute:
N = 2R, total = 0
for k in 0.. while (2k+1)^2 + 1 <= N^2:
  rem = N*N - (2k+1)**2
  m = isqrt(rem)  # (2m+1)^2 <= rem -> 2m+1 <= isqrt(rem), m = (isqrt(rem)-1)//2
  cnt_j = (isqrt(rem)-1)//2 ... careful: need 2m+1 <= isqrt(rem). If rem >= 1, isqrt(rem) >= 1. m = (isqrt(rem)-1)//2. Then cnt = 1 + 2*m. But also need rem >= 1 for any j (j=0 requires (0.5)^2 <= S i.e. 1 <= 4S = rem... wait).

Let's redo: S = R^2 - (k+0.5)^2. Condition for j: (|j|+0.5)^2 <= S. With j=0: 0.25 <= S ⟺ 1 <= 4S. 4S = 4R^2 - (2k+1)^2 = N^2 - (2k+1)^2 = rem. So j=0 allowed iff rem >= 1. Then for general j=t: (t+0.5)^2 <= S ⟺ (2t+1)^2 <= 4S = rem. So max t with (2t+1)^2 <= rem: t = (isqrt(rem)-1)//2, and valid only if rem >= 1 (isqrt(rem)>=1 gives t=0 valid when 1 <= rem). Actually if rem >= 1, isqrt(rem) >= 1, t = (1-1)//2 = 0 → valid. Good. So cnt_j = 1 + 2*((isqrt(rem)-1)//2).

Total = sum over k of w_k * cnt_j where w_0 = 1, w_k = 2 for k >= 1.

Loop while (2k+1)^2 + 1 <= N^2, i.e., rem >= 1.

Let's verify with R=2: N=4, N^2=16. k=0: rem = 16-1=15, isqrt=3, t=(3-1)//2=1, cnt=3. w=1 → 3. k=1: (3)^2=9, rem=16-9=7, isqrt=2, t=0, cnt=1, w=2 → 2. k=2: (5)^2=25 > 15 stop. Total = 5. ✓

R=4: N=8, N^2=64. k=0: rem=63, isqrt=7, t=3, cnt=7 → 7. k=1: rem=64-9=55, isqrt=7, t=3, cnt=7, w=2 →14. k=2: rem=64-25=39, isqrt=6, t=2, cnt=5, w=2→10. k=3: rem=64-49=15, isqrt=3, t=1, cnt=3, w=2→6. k=4: 81>63 stop. Total=7+14+10+6=37 ✓

R=26: expect 2025 = 45^2. Trust.

Code:

import sys
from math import isqrt
R = int(sys.stdin.readline())
N = 2*R
total = 0
k = 0
while True:
    a = 2*k+1
    if a*a + 1 > N*N: break
    rem = N*N - a*a
    cnt = 1 + 2*((isqrt(rem)-1)//2)
    total += cnt if k == 0 else 2*cnt
    k += 1
print(total)

Loop up to 1e6 with isqrt — fine.

Speed: isqrt on ~4e12 numbers, 1e6 iterations — fine in Python (~1-2s). Could optimize but fine.

Actually we could reduce: symmetry, but ok.

Alternative faster: use a smarter approach but not needed.

Let's optimize slightly by using a local variable for math.isqrt.
</thinking>

## Analysis

We need to count integer pairs $(i,j)$ with $(|i|+0.5)^2 + (|j|+0.5)^2 \le R^2$.

Multiply everything by 4 to stay in integers: let $N = 2R$. Then the condition becomes
$$(2|i|+1)^2 + (2|j|+1)^2 \le N^2$$

For each $k = |i|$, we need the largest $t = |j|$ with $(2t+1)^2 \le N^2 - (2k+1)^2 =: \text{rem}$.
So $t = \lfloor(\lfloor\sqrt{\text{rem}}\rfloor - 1)/2\rfloor$, and the count of valid $j$ values is $1 + 2t$ (one for $j=0$, two for each positive $|j|\le t$).

The weight for $|i| = k$ is 1 when $k=0$ and 2 otherwise (for $i = \pm k$).

Verification with $R=2$: $N=4$, $N^2=16$.
- $k=0$: rem=15, isqrt=3, t=1, cnt=3 → 3
- $k=1$: rem=7, isqrt=2, t=0, cnt=1 → 2·1=2
- total = 5 ✓

Verification with $R=4$: $N=8$: $k=0$: rem=63, isqrt=7, t=3, cnt=7 → 7; $k=1$: rem=55, t=3, cnt=7 → 14; $k=2$: rem=39, isqrt=6, t=2, cnt=5 → 10; $k=3$: rem=15, t=1, cnt=3 → 6. Total = 37 ✓

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    N = 2 * R
    NN = N * N
    total = 0
    k = 0
    isqrt_ = isqrt
    while True:
        a = 2 * k + 1
        if a * a + 1 > NN:
            break
        rem = NN - a * a
        cnt = 1 + 2 * ((isqrt_(rem) - 1) // 2)
        if k == 0:
            total += cnt
        else:
            total += 2 * cnt
        k += 1
    sys.stdout.write(str(total) + "\n")

main()
```