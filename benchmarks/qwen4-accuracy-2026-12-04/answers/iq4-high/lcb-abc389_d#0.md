<thinking>
We need count of integer pairs (i,j) such that (i+0.5)^2 + (j+0.5)^2 <= R^2 (max over corners). Since all four points, the farthest is at max |i|, |j| combination... Actually the four corners are (i±0.5, j±0.5); the distance squared max = (|i|+0.5)^2 + (|j|+0.5)^2.

So count pairs (i,j) integers with (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2.

Let a = |i|, b = |j| >= 0 integers, need (a+0.5)^2 + (b+0.5)^2 <= R^2, i.e., (2a+1)^2 + (2b+1)^2 <= 4R^2.

Count = sum over a=0..A of (number of b>=0 with (2b+1)^2 <= 4R^2 - (2a+1)^2).

R up to 1e6, so A up to ~1e6. Simple loop over a with computing max b via integer sqrt. That's 1e6 iterations, fine.

For each a, m = 4R^2 - (2a+1)^2. b_max = floor((sqrt(m)-1)/2). Count of b from 0 to b_max = b_max+1 if m >= 1 else 0.

Then weight: number of i values with |i|=a: 1 if a==0, else 2. Same for b: b=0 counts once, b>=1 counts twice. So total count = sum over a with weight_w(a) * (count over b of weight_b(b)).

Better: define f(a) = number of b >= 0 satisfying condition. Then weight for b: b=0 weight 1, b>=1 weight 2. So weighted count B(a) = 2*b_max + 1 (if b_max >= 0), since b from 0..b_max gives 1 + 2*b_max. If b_max < 0, contribution 0.

Then total = sum over a=0..A of (2 if a>0 else 1) * B(a) — but careful, only where B(a) > 0.

Compute b_max via math.isqrt. m = 4R^2 - (2a+1)^2. s = isqrt(m). b_max = (s-1)//2. Condition (2b+1)^2 <= m: largest odd 2b+1 <= s, so 2b+1 <= s if s odd; if s even then largest odd <= s is s-1. b_max = (s-1)//2 works for both: s odd -> (s-1)/2; s even -> (s-2)/2 = (s-1)//2. Yes.

Need m >= 0. If m < 0, skip.

Loop of 1e6 with isqrt — fine in Python (maybe ~1-2 sec). Could speed by sorting but ok.

Actually we can do smarter but let's just loop. Use sys.stdin.

Let me verify sample: R=2. 4R^2 = 16. a=0: (1)^2=1, m=15, s=3, b_max=1, B=3. weight a=0 → 1 → 3. a=1: 9, m=7, s=2, b_max=0, B=1, weight 2 → 2. Total 5. a=2: 25 > 16 skip. Total 5. ✓

R=4: 4R^2=64. a=0: 1, m=63, s=7, b_max=3, B=7 → 7. a=1: 9, m=55, s=7, b_max=3, B=7, weight2 →14. a=2: 25, m=39, s=6, b_max=2, B=5, weight 2 → 10. a=3: 49, m=15, s=3, b_max=1, B=3, weight2 → 6. a=4: 81>64. Total 7+14+10+6 = 37. ✓

R=26: expect 2025 = 45^2. Let's trust.

Write code.

Optimization: break when (2a+1)^2 > 4R^2.

```python
import sys
from math import isqrt
def main():
    R = int(sys.stdin.read().split()[0])
    N = 4*R*R
    total = 0
    a = 0
    while True:
        t = (2*a+1)**2
        if t > N:
            break
        s = isqrt(N - t)
        total += 2*(s-1)//2 + 1
        a += 1
    total -= (2*(( (isqrt(N-1)) -1)//2) + 1)  # subtract weight 1 extra for a=0... 
```

Hmm careful: I used weight 2 for all a including 0, then subtract weight for a=0 once (weight should be 1, so subtract 1*B(0)). But B(0) must exist. Simpler: handle a=0 separately.

Let me write:

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    N = 4*R*R
    total = 0
    # a = 0
    s = isqrt(N - 1)
    total += (s-1)//2 * 2 + 1
    a = 1
    while True:
        t = (2*a+1)**2
        if t > N:
            break
        s = isqrt(N - t)
        total += 2 * ((s-1)//2 * 2 + 1)
        a += 1
    print(total)
main()
```

N-1 >= 3 > 0 for R>=1. Fine.

Speed: loop 1e6 with isqrt calls — should be under 1s typically. Let's maybe optimize slightly: instead of isqrt each time, could incrementally track. Alternative approach: iterate over a and maintain s decreasing. Since N - t decreases as a increases, s decreases. We can start s = isqrt(N-1) and decrement while (2s+1)^2 > N - t. Total decrements over whole loop is bounded by initial s ~ 2R = 2e6. So total operations ~3e6 in pure Python — similar. isqrt is C-implemented and fast; the loop overhead is the main cost. Fine.

Let me just keep the isqrt approach but maybe use a local variable for isqrt.

Done.
</thinking>

## Analysis

A square centered at integer point $(i,j)$ has corners at $(i\pm0.5, j\pm0.5)$. The farthest corner from origin has squared distance $(|i|+0.5)^2 + (|j|+0.5)^2$. So we need to count integer pairs with:

$$(|i|+0.5)^2 + (|j|+0.5)^2 \le R^2 \iff (2|i|+1)^2 + (2|j|+1)^2 \le 4R^2$$

Let $N = 4R^2$, $a=|i|$, $b=|j| \ge 0$. For each $a$ with $(2a+1)^2 \le N$, let $m = N-(2a+1)^2$, $s = \lfloor\sqrt{m}\rfloor$. The largest odd number $\le s$ is $2\lfloor(s-1)/2\rfloor+1$, so $b_{max} = \lfloor(s-1)/2\rfloor$.

Number of valid $j$ for a fixed $a$: $b=0$ gives 1 square (i.e. $j=0$), each $b\ge1$ gives 2 values of $j$, so count $= 2\cdot b_{max}+1$. Similarly $a=0$ contributes weight 1, else weight 2.

Verification with $R=4$: $N=64$: $a=0$: $s=7\Rightarrow 7$; $a=1$: $m=55,s=7\Rightarrow 2\cdot7=14$; $a=2$: $m=39,s=6\Rightarrow 2\cdot5=10$; $a=3$: $m=15,s=3\Rightarrow 2\cdot3=6$; total $37$ ✓

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    N = 4 * R * R
    _isqrt = isqrt

    # a = 0 (weight 1)
    s = _isqrt(N - 1)
    total = (s - 1) // 2 * 2 + 1

    a = 1
    while True:
        t = (2 * a + 1) * (2 * a + 1)
        if t > N:
            break
        s = _isqrt(N - t)
        total += 2 * ((s - 1) // 2 * 2 + 1)
        a += 1

    sys.stdout.write(str(total) + "\n")

main()
```