<thinking>
We need to count X in [1,N] such that X = 2^a * b^2 with a,b positive integers.

Write X = 2^k * m where m odd. X = 2^a b^2. Let's characterize: X is good iff X = 2^a * b^2. Since b^2 = 2^{2t} * c^2 with c odd, X = 2^{a+2t} c^2. So X good iff X = 2^e * c^2 where c odd, e >= 1 (since a>=1, we can take e = a+2t >= 1). Actually a can be any positive integer and t >= 0, so e >= 1. So X is good iff X = 2^e * c^2 with c odd and e >= 1.

Hmm, but also e can be larger; the set is: all X such that X/2^e is an odd perfect square for some e>=1. Equivalently, write X = 2^v * odd, then condition: v >= 1 and odd part is a perfect square? Not exactly — e needn't equal v; if e > v, then 2^{e-v} * c^2 = odd part... no, X = 2^e c^2 with c odd requires e = v exactly (since c odd). So condition is: v >= 1 and odd part is a perfect square. Wait, e must equal v since c is odd. So X = 2^v * s with s odd, X good iff v >= 1 and s is a perfect square.

Hmm, but then for X=4: v=2, s=1, yes good. 8: v=3, s=1 good. 16 good. 18 = 2 * 9 good. 2: 2*1 good. What about 400 = 2^4 * 25, v=4, s=25 good.

But wait sample 1: N=20 gives 2,4,8,16,18 = 5. Let's check: numbers 2^v * square with odd square: v=1: 2*1=2, 2*9=18, 2*25=50... v=2: 4, 4*9=36, v=3: 8, 8*9=72. v=4: 16, 16*9=144. So <=20: 2,4,8,16,18 = 5. ✓.

So count = number of pairs (v, c) with c odd positive, 2^v * c^2 <= N, v >= 1. But is this representation unique? Yes, since v and s determined by X. So count = sum over odd c >= 1 of floor(log2(N/c^2)) ... i.e., number of v>=1 with 2^v <= N/c^2, which is floor(log2(N/c^2)) if N/c^2 >= 1, i.e., count of v = floor(log2(floor(N/c^2))) when N/c^2 >= 1.

c odd, c^2 <= N so c <= sqrt(N) <= 10^9. That's too many iterations for Python (10^9). Need smarter.

Let k = floor(log2(N/c^2)). Count over c: sum. Group by ranges. Alternative: count pairs = number of (v, c) with 2^v c^2 <= N. Let's define f(N) = sum_{v>=1} #{odd c : c^2 <= N/2^v} = sum_{v>=1} #{odd c <= sqrt(N/2^v)}.

Number of odd c <= M is floor((M+1)/2) = ceil(M/2) for integer M... Let's compute: number of odd integers in [1, floor(sqrt(N/2^v))].

For each v from 1 to 60 (since 2^60 > 10^18), compute t = isqrt(N // 2^v), and count odd numbers <= t = (t+1)//2. Sum over v where t >= 1.

Let's verify with N=20: v=1: N//2 = 10, isqrt=3, odd count = 2 (1,3) → 2. v=2: 20//4=5, isqrt=2, odd count = 1 → 1. v=3: 20//8=2, isqrt=1, count 1. v=4: 20//16=1, isqrt=1, count 1. v=5: 20//32=0, stop. Total = 2+1+1+1 = 5. ✓

N=400: v=1: 200, isqrt=14, odd = 7 (1,3,5,7,9,11,13) → 7. v=2: 100, isqrt=10, odd <=10: 1,3,5,7,9 = 5. v=3: 50, isqrt=7, odd: 1,3,5,7 = 4. v=4: 25, isqrt=5, odd: 1,3,5 = 3. v=5: 12, isqrt=3, odd: 1,3 = 2. v=6: 6, isqrt=2, odd: 1 = 1. v=7: 3, isqrt=1, =1. v=8: 1, isqrt=1, =1. Total = 7+5+4+3+2+1+1+1 = 24. ✓

Great.

Use math.isqrt (Python 3.8+).

Code:

import sys, math
N = int(sys.stdin.read().split()[0])
ans = 0
v = 1
while (N >> v) >= 1:
    t = math.isqrt(N >> v)
    ans += (t+1)//2
print(ans)

Wait N >> v for v up to 60. Loop while N >> v > 0.

Done.
</thinking>

## Analysis

**Characterizing good integers:**

Write $X = 2^v \cdot s$ with $s$ odd. If $X = 2^a b^2$, write $b = 2^t c$ with $c$ odd, so $X = 2^{a+2t} c^2$. Since $c$ is odd, we must have $v = a + 2t \ge 1$ (as $a \ge 1$) and $s = c^2$ is an odd perfect square.

Conversely, if $X = 2^v \cdot c^2$ with $v \ge 1$ and $c$ odd, it's good. So:

**$X$ is good $\iff$ the odd part of $X$ is a perfect square and $X$ is even.**

**Counting:** Each good integer corresponds to exactly one pair $(v, c)$ with $v \ge 1$, $c$ odd, $2^v c^2 \le N$. So

$$\text{answer} = \sum_{v \ge 1} \#\{c \text{ odd} : c \le \lfloor\sqrt{\lfloor N/2^v\rfloor}\rfloor\}$$

Only $v \le 59$ matters since $N \le 10^{18}$. Number of odd integers in $[1, t]$ is $(t+1)//2$.

**Check with N=20:** $v=1:\lfloor\sqrt{10}\rfloor=3\to2$; $v=2:\lfloor\sqrt5\rfloor=2\to1$; $v=3:1\to1$; $v=4:1\to1$. Total $5$ ✓

**Check with N=400:** $7+5+4+3+2+1+1+1=24$ ✓

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    N = int(data[0])
    ans = 0
    v = 1
    while (N >> v) >= 1:
        t = isqrt(N >> v)
        ans += (t + 1) // 2
        v += 1
    print(ans)

main()
```