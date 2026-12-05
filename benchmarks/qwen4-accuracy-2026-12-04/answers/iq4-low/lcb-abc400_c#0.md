<thinking>
We need count of X ≤ N such that X = 2^a * b^2 with a,b positive integers.

Every such X can be written uniquely: write X = 2^k * m with m odd. Then X = 2^a b^2 iff... Let's think. X good iff X/2^v2(X)... Actually condition: X = 2^a * b^2. If we let v = v2(X), and m odd part. b = 2^c * d, d odd. Then X = 2^(a+2c) d^2, so v = a+2c, odd part m = d^2. So condition: odd part of X must be a perfect square. Then choose a = v - 2c with a ≥ 1... wait need a positive? "pair of positive integers (a,b)". So a ≥ 1, b ≥ 1. Hmm, a must be positive. But then if v is even, a = v - 2c can be 0 — but we can just take a=2, b odd part... let's check: X = 2^v * m with m square. If v even, v=2e: X = 2^2 * (2^(e-1) * d)^2 with e≥1? If v=0, then X = m odd square, and we need a ≥ 1: X = 2^a b^2, with 2^a dividing... v=0 means X odd, but 2^a with a≥1 divides X, contradiction. So odd X > 1 not good unless X = ... hmm but sample: 1? Let's check: 1 = 2^a b^2 requires 2^a | 1, a≥1 impossible. So 1 is not good? Sample 20: good numbers 2,4,8,16,18 — indeed 1 not included. And 18 = 2 * 3^2. So condition: odd part is perfect square, and if v2 = 0 (X odd), then not good unless... X=1 not good. Actually X odd with odd part a square: X = m^2 odd, then need a≥1 gives even number, contradiction. So odd X not good. Wait but what about X = 1? Not good.

Hmm, but wait: standard problem (AtCoder ABC? "Count Good Integers" — I recall answer is count of numbers with odd part a perfect square, minus... let's verify with sample 20: numbers ≤20 with odd part a perfect square and even: 2 (odd part 1 ✓), 4 ✓, 8 ✓, 16 ✓, 18 = 2*9 ✓, 32 >20. Also 2*1=2, 2*4=8, 2*9=18, 2*16=32. And 4*k where... let's count all: good X = 2^a b^2. Numbers ≤20: 2 (a=1,b=1), 4 (a=2,b=1), 8, 16, 18. Also 2*2^2=8, yes. What about 12 = 4*3 not square odd part. So 5. Matches.

Now count even X ≤ N with odd part perfect square. Equivalent: X = 2^a * b^2 where... simpler: count pairs? Let's count directly: for each even X, X = 2^v m, m odd square. Count of even X ≤ N with odd part a square = sum over odd squares m ≤ N of number of v ≥ 1 with 2^v m ≤ N.

Alternatively count = number of X ≤ N such that X/2^v2(X) is a perfect square and X even.

N up to 1e18. Approach: iterate over b? Better: for each a from 1 to 60, count b such that 2^a b^2 ≤ N with odd... risk of double counting. Use set? Too large.

Better: count = sum over v≥1 of #{odd m: m square, 2^v m ≤ N}. Since m odd square = (2k+1)^2. So count = sum_{v=1}^{60} #{k≥0 : (2k+1)^2 ≤ N / 2^v}.

Number of odd integers t with t^2 ≤ M is: t ≤ sqrt(M), odd count = ceil(floor_sqrt(M)/2)... count of odd t in [1, s] where s = isqrt(M) is (s+1)//2.

So count = sum over v with 2^v ≤ N of (isqrt(N >> v) + 1) // 2.

Check sample: N=20. v=1: N>>1=10, isqrt=3, (3+1)//2=2 → t=1,3 → X=2,18 ✓. v=2: 5, isqrt=2, (2+1)//2=1 → t=1, X=4 ✓. v=3: 2, isqrt=1, (1+1)//2=1 → X=8 ✓. v=4: 1, isqrt=1, count 1 → X=16 ✓. v=5: 0 → stop. Total = 2+1+1+1 = 5 ✓.

Sample 2: N=400. v=1: 200, isqrt=14, (15)//2=7 → odd 1,3,5,7,9,11,13. v=2: 100, isqrt=10, 11//2=5 → 1,3,5,7,9. v=3: 50, isqrt=7, 8//2=4 → 1,3,5,7. v=4: 25, isqrt=5, 6//2=3. v=5: 12, isqrt=3, 4//2=2. v=6: 6, isqrt=2, 3//2=1. v=7: 3, isqrt=1, 1. v=8: 1, isqrt=1, 1. Total: 7+5+4+3+2+1+1+1=24 ✓.

Great.
</thinking>

**Solution approach**

Write a good integer as X = 2^v · m with m odd. Since b = 2^c·d (d odd), X = 2^(a+2c)·d², so X is good exactly when its odd part m is a perfect square **and** X is even (a ≥ 1 requires at least one factor 2; e.g. X = 1 is not good).

So the answer is:

$$\sum_{v\ge 1,\;2^v\le N} \#\{t \text{ odd}: t^2 \le \lfloor N/2^v\rfloor\} = \sum_{v\ge1}\left\lfloor\frac{\lfloor\sqrt{N/2^v}\rfloor+1}{2}\right\rfloor$$

```python
import sys
from math import isqrt

def main():
    N = int(sys.stdin.readline().strip())
    total = 0
    v = 1
    while (N >> v) > 0:
        M = N >> v
        s = isqrt(M)
        total += (s + 1) // 2
        v += 1
    print(total)

main()
```