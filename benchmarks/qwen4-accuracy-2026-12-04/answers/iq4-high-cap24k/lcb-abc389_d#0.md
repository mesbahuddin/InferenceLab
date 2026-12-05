<thinking>
We need count of integer pairs (i,j) such that (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2.

Let a = |i|, b = |j| >= 0. Count = sum over a>=0 of ... We need for each a from 0 to ... , count of b >= 0 with (a+0.5)^2 + (b+0.5)^2 <= R^2, i.e., (b+0.5)^2 <= R^2 - (a+0.5)^2, so b+0.5 <= sqrt(R^2 - (a+0.5)^2), b <= sqrt(R^2-(a+0.5)^2) - 0.5. Let M = floor of that. Number of b >= 0 is M+1 if the value >= 0 else 0 (when a+0.5 > R, no b).

Weight: number of (i,j) pairs with given a=0: weight 1; a>=1: weight 2 for i. Similarly for b within count, b=0 weight 1, b>=1 weight 2.

Simplest: compute count = sum over a of w(a) * f(a) where w(a) = 1 if a==0 else 2, f(a) = number of b>=0 with (b+0.5)^2 <= S = R^2 - (a+0.5)^2. f(a) = 0 if S < 0.25 (i.e. b=0 gives 0.25 > S)... Actually f(a) counts b such that b^2 + b + 0.25 <= S. Compute m = floor(sqrt(S) - 0.5) but careful with floating point. Better: find max b with (2b+1)^2 <= 4S... Let's use integers: multiply by 4: (2a+1)^2 + (2b+1)^2 <= 4R^2. So count pairs of non-negative integers (a,b) with (2a+1)^2+(2b+1)^2 <= N where N = 4R^2.

So compute total = sum over a=0..  while (2a+1)^2 <= N-1, of weight_a * f(a) where f(a) counts b with (2b+1)^2 <= N - (2a+1)^2.

For f(a): let T = N - (2a+1)^2. Need (2b+1)^2 <= T. 2b+1 <= isqrt(T) (if T>=1). Let s = isqrt(T); max odd number <= s: if s even, s-1 else s. Then 2b+1 <= k → b <= (k-1)/2. So count of b = (k-1)//2 + 1 = (k+1)//2.

Then weight: for a: w = 2 if a>=1 else 1. But careful: f(a) counts b from 0 upward; the weight for b dimension: each b>=1 counted twice (positive and negative), b=0 once. So total = sum over a>=0 sum over b satisfying of w(a)*w(b) where w(x) = 1 if x==0 else 2.

So compute: A = sum_{a} w(a)*f(a) doesn't include weight on b properly. Let's just compute directly: total = sum_{a=0}^{...} w(a) * (2*f(a) - 1) if f(a) > 0 else 0. Because sum over b of w(b) = 1 + 2*f'(a) where f'(a) = number of b>=1 = f(a) - 1. So sum = 1 + 2*(f(a)-1) = 2f(a)-1.

So total = sum over a with f(a) >= 1 of w(a)*(2*f(a)-1).

Check R=2: N=16. a=0: (1)^2=1, T=15, s=isqrt(15)=3, k=3 (odd), b count = (3+1)//2 = 2 → b=0,1 (since (2*1+1)^2=9<=15 yes). f=2, w=1 → 2*2-1=3. a=1: (3)^2=9 <= 15, T=16-9=7, s=2, k=1, count=(1+1)//2=1 → f=1, w=2 → 2*1-1=1. a=2: (5)^2=25 > 15 stop. Total=4? But expected 5. Hmm.

Wait, check a=1: square center at (1.5, 0.5): corners at (1,0),(1,1),(2,0),(2,1) — farthest corner (2,1) distance sqrt(5)≈2.236 > 2. So the square with center (1.5,0.5) is NOT inside circle radius 2. Indeed the expected answer is 5: center plus 4 adjacent (those with centers (±1,0),(0,±1)). So a=1,b=0: corner (1.5,0.5) distance sqrt(2.5)=1.58<=2 fine. a=0,b=1 same. a=0,b=0. a=1,b=1 fails.

So for a=0: b can be 0,1 → 2 values, but with weights: w(0)*w(0)=1, w(0)*w(1)=2, so total for a=0 is 1+2=3 ✓. For a=1: b=0 only, weight 2 → 2. Total = 5 ✓. But my formula gave f(1)=1, w=2, 2*1-1 = 1. That's wrong: f(1)=1 means b=0 only, sum of w(b) = 1, not 2*1-1=1... wait 2f-1 = 1, and correct sum over b of w(b) for b in {0} is 1. Yes =1. Then a=1 contributes w(a)*1 = 2*1 = 2. I forgot multiplying... Actually total = sum w(a) * (sum_b w(b)) = 1*3 + 2*1 = 5. My formula: for a=0, w=1, (2f-1)=3 → 3. For a=1, w=2, (2f-1)=1 → 2. Total 5. I mis-added. Good.

Check R=4: N=64. a=0: T=63, s=7, k=7, count=(7+1)//2=4 → f=4, sum_b = 7, w=1 → 7. a=1: 9, T=55, s=7, k=7, count=4, sum_b=7, w=2 → 14. a=2: 25, T=39, s=6, k=5, count=3 → sum_b=5, w=2 → 10. a=3: 49, T=15, s=3, k=3, count=2 → sum_b=3, w=2 → 6. a=4: 81 > 63 stop. Total = 7+14+10+6 = 37 ✓.

Great. Note condition (2a+1)^2 <= N - 1 ensures T>=1.

Loop up to a where (2a+1)^2 <= 4R^2 - 1, so a up to about R. R up to 1e6, so 1e6 iterations — fine.

Code:

import sys, math
def main():
    R = int(input())
    N = 4*R*R
    total = 0
    a = 0
    while True:
        aa = (2*a+1)**2
        if aa > N - 1: break
        T = N - aa
        s = math.isqrt(T)
        if s % 2 == 0: s -= 1
        f = (s+1)//2
        w = 1 if a == 0 else 2
        total += w * (2*f - 1)
        a += 1
    print(total)

Edge: if f == 0? s >= 1 since T >= 1 → isqrt(1)=1 → s=1 odd → f=1. So f>=1 always. Good.

Check R=26: expected 2025 = 45^2. Let's trust.

Rough estimate: area ≈ π R^2 ... hmm 2025 = 45². Interesting. Let's quickly sanity-check via approximate: count ≈ π(R)^2? π*676 ≈ 2123. Close enough given boundary.

Actually let's verify by mental computation? Hard. Let's trust formula; but let's double check the containment condition: square centered at (i+0.5? no). The problem states: find integer pairs (i,j) such that all four points (i+0.5,j+0.5), etc. are within R of origin. So the square spans [i-0.5, i+0.5]×[j-0.5,j+0.5]. Condition: (|i|+0.5)^2+(|j|+0.5)^2 <= R^2. Multiply by 4: (2|i|+1)^2 + (2|j|+1)^2 <= 4R^2. Correct.

Let me verify R=26 quickly by computing sum: N = 4*676 = 2704. We need sum over a of w(a)*(2*f(a)-1).

Alternatively, count total number of pairs (i,j) — expected 2025 = 45^2. Hmm, suspicious but plausible since 26 gives exact? Let's compute approximately: The number of lattice points with (a+0.5)^2+(b+0.5)^2 <= 676 — area of circle radius 26.5 region? Actually region approximated by circle radius 26.5: area π*26.5² = 2206. Hmm 2025 differs by ~8%. Let's compute more carefully.

Number of pairs (i,j) = sum over a>=0,b>=0 with condition of w(a)w(b) = area estimate of circle radius sqrt(2)*... Let's compute: the count of (i,j) integer points with (i+.5)^2+(j+.5)^2 <= R^2 approximates the area of a disk of radius R (each unit square of the (i,j) lattice corresponds to area 1 region). Actually more precisely, the count equals the number of unit squares fully contained; each unit square centered at integer point... hmm, the square for (i,j) is centered at (i,j) with corners at ±0.5 — no wait, the square is [i-0.5,i+0.5]×[j-0.5,j+0.5] which is a unit square centered at (i,j)?? No — the problem says the circle is centered at the center of one of these squares. Squares in tiling have corners at half-integers, centers at integer points. So the circle is centered at (0,0) which is the center of the square with corners (±0.5,±0.5). Squares contained: those [i-0.5,i+0.5]... wait no. If square corners are at (i±0.5, j±0.5)? Then center is (i,j). Hmm, the four points given: (i+0.5,j+0.5),(i+0.5,j-0.5),(i-0.5,j+0.5),(i-0.5,j-0.5) — those are the corners of a unit square centered at (i,j). And the count for R=2 gave 5, which is the count of squares with centers (0,0),(±1,0),(0,±1) inside circle radius 2. Yes consistent with my formula.

Now the count of such squares ≈ area of circle radius R - something. Number of unit squares fully inside a disk of radius R: roughly π R² - perimeter stuff ≈ πR² - 2R*something. For R=2: 5 vs π*4=12.6. For R=4: 37 vs π*16=50.3. For R=26: 2025 vs π*676=2123.7. Ratio: differences 7.6, 13.3, 98.7 — roughly linear in R: 3.8R, 3.3R, 3.8R. Plausible. Good.

Let me actually compute R=26 to double-check with a quick mental/manual computation... that's 26 iterations. Let's do it.

N = 2704.

For each a from 0, compute (2a+1)^2, T = 2704 - that, s = isqrt(T), adjust to odd (if even subtract 1), f = (s+1)//2, sum_b = 2f-1, weight w.

a=0: 1, T=2703, isqrt(2703): 51²=2601, 52²=2704 → 51. s=51 odd. f=(52)//2=26. sum_b=51. w=1 → 51.
a=1: 9, T=2695, isqrt=51 (2601≤2695<2704). s=51, f=26, sum_b=51, w=2 → 102.
a=2: 25, T=2679, s=51, sum_b=51, w=2 → 102.
a=3: 49, T=2655, s=51 (2601≤2655), f=26, sum_b=51, w=2 → 102.
a=4: 81, T=2623, s=51, sum_b=51, w=2 → 102.
a=5: 121, T=2583, 50²=2500, 51²=2601>2583 → s=50, even → 49. f=25, sum_b=49, w=2 → 98.
a=6: 169, T=2535, s=50→49, f=25, sum_b=49, w=2 → 98.
a=7: 225, T=2479, 49²=2401, 50²=2500>2479 → s=49 odd, f=25, sum_b=49, w=2 → 98.
a=8: 289, T=2415, 49²=2401≤2415, 50²=2500> → s=49, f=25, sum_b=49, w=2 → 98.
a=9: 361, T=2343, 48²=2304≤2343 → s=48, even→47, f=24, sum_b=47, w=2 → 94.
a=10: 441, T=2263, 47²=2209≤2263, 48²=2304> → s=47 odd, f=24, sum_b=47, w=2 → 94.
a=11: 529, T=2175, 46²=2116≤2175, 47²=2209> → s=46 even→45, f=23, sum_b=45, w=2 → 90.
a=12: 625, T=2079, 45²=2025≤2079, 46²=2116> → s=45 odd, f=23, sum_b=45, w=2 → 90.
a=13: 729, T=1975, 44²=1936≤1975, 45²=2025> → s=44 even→43, f=22, sum_b=43, w=2 → 86.
a=14: 841, T=1863, 43²=1849≤1863 → s=43 odd, f=22, sum_b=43, w=2 → 86.
a=15: 961, T=1743, 41²=1681≤1743, 42²=1764> → s=41 odd, f=21, sum_b=41, w=2 → 82.
a=16: 1089, T=1615, 40²=1600≤1615 → s=40 even→39, f=20, sum_b=39, w=2 → 78.
a=17: 1225, T=1479, 38²=1444≤1479, 39²=1521> → s=38 even→37, f=19, sum_b=37, w=2 → 74.
a=18: 1369, T=1335, 36²=1296≤1335, 37²=1369> → s=36 even→35, f=18, sum_b=35, w=2 → 70.
a=19: 1521, T=1183, 34²=1156≤1183 → s=34 even→33, f=17, sum_b=33, w=2 → 66.
a=20: 1681, T=1023, 31²=961≤1023, 32²=1024>1023 → s=31 odd, f=16, sum_b=31, w=2 → 62.
a=21: 1849, T=855, 29²=841≤855 → s=29 odd, f=15, sum_b=29, w=2 → 58.
a=22: 2025, T=679, 26²=676≤679 → s=26 even→25, f=13, sum_b=25, w=2 → 50.
a=23: 2209, T=495, 22²=484≤495 → s=22 even→21, f=11, sum_b=21, w=2 → 42.
a=24: 2401, T=303, 17²=289≤303 → s=17 odd, f=9, sum_b=17, w=2 → 34.
a=25: 2601, T=103, 10²=100≤103 → s=10 even→9, f=5, sum_b=9, w=2 → 18.
a=26: 2705 > 2703 → stop.

Now sum: a=0:51; a=1..4: 102*4=408 → total 459; a=5..8: 98*4=392 → 851; a=9,10: 94*2=188 → 1039; a=11,12: 90*2=180 → 1219; a=13,14: 86*2=172 → 1391; a=15: 82 → 1473; a=16: 78 → 1551; a=17: 74 → 1625; a=18: 70 → 1695; a=19: 66 → 1761; a=20: 62 → 1823; a=21: 58 → 1881; a=22: 50 → 1931; a=23: 42 → 1973; a=24: 34 → 2007; a=25: 18 → 2025. ✓

Great, matches 2025.

Code it up.
</thinking>

## Approach

A square with integer pair $(i,j)$ has corners $(i\pm0.5, j\pm0.5)$. It's fully inside the circle of radius $R$ centered at origin iff the farthest corner satisfies:

$$(|i|+0.5)^2 + (|j|+0.5)^2 \le R^2$$

Multiplying by 4 (to stay in exact integers):

$$(2|i|+1)^2 + (2|j|+1)^2 \le 4R^2 = N$$

So for each $a = |i| \ge 0$ with $(2a+1)^2 \le N-1$, let $T = N-(2a+1)^2$; we need the largest odd $k = 2b+1 \le \lfloor\sqrt{T}\rfloor$. If $s=\lfloor\sqrt T\rfloor$ is even, use $k=s-1$, else $k=s$. Then the number of valid $b$ is $f=(k+1)//2$.

Since $i=0$ counts once but $i\ne 0$ counts twice (and same for $j$), the weight for coordinate value $x$ is $w(x)=1$ if $x=0$ else $2$. Summing over valid $b$: $1 + 2(f-1) = 2f-1$. Multiply by $w(a)$ and sum over all $a$.

Verified by hand on all three samples (R=2 → 5, R=4 → 37, R=26 → 2025).

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    N = 4 * R * R
    total = 0
    a = 0
    limit = N - 1
    while True:
        aa = (2 * a + 1) ** 2
        if aa > limit:
            break
        T = N - aa
        s = isqrt(T)
        if s % 2 == 0:
            s -= 1
        f = (s + 1) // 2   # number of valid b >= 0
        w = 1 if a == 0 else 2
        total += w * (2 * f - 1)
        a += 1
    print(total)

main()
```