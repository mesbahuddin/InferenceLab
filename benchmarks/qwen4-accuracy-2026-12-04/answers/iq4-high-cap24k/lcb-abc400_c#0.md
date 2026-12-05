<thinking>
We need to count integers X in [1, N] such that X = 2^a * b^2 for positive integers a, b (a ≥ 1? "pair of positive integers (a,b)" — both positive, so a ≥ 1, b ≥ 1).

Hmm, wait: for 400 = 2^2 * 10^2, a=2, b=10. Note that 400 could also be 2^0 * 20^2 but a must be positive. Let's check sample 1: N=20, answer 5: 2,4,8,16,18. Let's compute: numbers of form 2^a * b^2 with a≥1, b≥1: a=1: 2*1=2, 2*4=8, 2*9=18, 2*16=32>20. So 2,8,18. a=2: 4*1=4, 4*4=16, 4*9=36>20. So 4,16. a=3: 8*1=8 (dup), 8*4=32>20. a=4: 16. Total distinct: 2,4,8,16,18 = 5. Good.

But note: any number of the form 2^a * b^2 with a ≥ 1 — including a=0 case 2^0*b^2 = b^2 which would be squares. Do squares get counted? E.g., 9 = 2^? b^2 — 9 = 2^a b^2 requires b=1 (9 = 2^a, no) or b=3 gives 9=2^0*9 but a must be positive. So 9 not counted, consistent with sample (9 not in list). 16 = 2^4 * 1 counted, also 2^2*2^2 = 16 = 2^2*4 yes. 1 = 2^a b^2 needs a=0, so 1 not counted. So the set is: X such that when we write X = 2^k * m with m odd, X = 2^a b^2 with a≥1... Let's characterize.

Write X = 2^k * m, m odd. X = 2^a * b^2. Write b = 2^c * d, d odd. Then X = 2^(a+2c) * d^2. So k = a + 2c and m = d^2 must be a perfect square. Conversely given X = 2^k * m with m odd perfect square, we need a ≥ 1 with a = k - 2c for some c ≥ 0. So condition: m is a perfect square, and there exists c ≥ 0 with a = k - 2c ≥ 1, i.e., k ≥ 1 (take c=0, a=k). Wait if k ≥ 1 then a=k, c=0 works. If k = 0, then a = -2c ≤ 0, so no. So condition: X = 2^k * m with k ≥ 1 and m odd perfect square. Equivalently X/2^k where k = v_2(X) must be an odd perfect square.

So count numbers X ≤ N with v_2(X) = k ≥ 1 and odd part a perfect square. So X = 2^k * t^2, t odd, k ≥ 1.

Count = sum over k≥1, t odd, 2^k * t^2 ≤ N.

N up to 1e18. k up to ~60. t up to sqrt(N/2^k). Sum over k: for each k, number of odd t with t^2 ≤ N/2^k, i.e., t ≤ floor(sqrt(N/2^k)), count of odd such = ceil(M/2) where M = floor(sqrt(floor(N/2^k)))? Careful: t^2 ≤ N / 2^k ⟺ 2^k t^2 ≤ N ⟺ t^2 ≤ floor(N / 2^k). So M_k = isqrt(N // 2^k). Number of odd t in [1, M_k] = (M_k + 1) // 2.

Total = sum_{k=1}^{59} (isqrt(N//2^k)+1)//2, for k where N//2^k ≥ 1.

Check N=20: k=1: 20//2=10, isqrt=3, (3+1)//2=2 (t=1,3) → 2, 18. k=2: 20//4=5, isqrt=2, (2+1)//2=1 (t=1) → 4. k=3: 20//8=2, isqrt=1, 1 → 8. k=4: 20//16=1, isqrt=1, 1 → 16. k=5: 0. Total = 2+1+1+1 = 5. ✓.

Check N=400: k=1: 200, isqrt=14, (15)//2=7 → t=1,3,5,7,9,11,13: 2*1=2,2*9=18,2*25=50,2*49=98,2*81=162,2*121=242,2*169=338. k=2: 100, isqrt=10, (11)//2=5 → t=1,3,5,7,9: 4,36,100,196,324. k=3: 50, isqrt=7, (8)//2=4 → 8,72,200,392. k=4: 25, isqrt=5, 3 → 16,144,400. k=5: 12, isqrt=3, 2 → 32, 288. k=6: 6, isqrt=2, 1 → 64. k=7: 3, isqrt=1, 1 → 128. k=8: 1, isqrt=1, 1 → 256. Sum: 7+5+4+3+2+1+1+1 = 24. ✓

Great.

Note all these are distinct because different k gives different v_2, and within same k different t gives different X. Good.

Code:

```python
import math
N = int(input())
total = 0
k = 1
while N >> k:
    total += (math.isqrt(N >> k) + 1) // 2
    k += 1
print(total)
```

Careful with reading input possibly with whitespace. Use sys.stdin.read().split().

math.isqrt available Python 3.8+. Fallback: use int(N**.5) with adjustment. I'll write my own isqrt to be safe.
</thinking>

## Analysis

Write `X = 2^k · m` with `m` odd. If `X = 2^a·b^2` with `a ≥ 1`, write `b = 2^c·d` (`d` odd), so `X = 2^(a+2c)·d^2`, giving `k = a+2c`, `m = d^2`.

- So `m` must be an odd perfect square.
- Conversely, if `k ≥ 1`, take `a = k, c = 0` — valid. If `k = 0`, we'd need `a = -2c ≤ 0`, impossible.

So the good integers are exactly `X = 2^k·t^2` with `k ≥ 1` and `t` odd (each `X` has a unique `k = v_2(X)`, so no double counting).

Count = Σ_{k ≥ 1} #{odd t : t² ≤ ⌊N / 2^k⌋} = Σ_{k ≥ 1} (isqrt(N >> k) + 1) // 2

Verification for N = 20: k=1→2 (2,18), k=2→1 (4), k=3→1 (8), k=4→1 (16) = 5 ✓
For N = 400: 7+5+4+3+2+1+1+1 = 24 ✓

```python
import sys

def isqrt(n):
    if n < 0:
        return 0
    if n == 0:
        return 0
    x = int(n ** 0.5)
    # adjust for floating point inaccuracies
    while x * x > n:
        x -= 1
    while (x + 1) * (x + 1) <= n:
        x += 1
    return x

def main():
    data = sys.stdin.read().split()
    N = int(data[0])
    total = 0
    k = 1
    while (N >> k) > 0:
        m = N >> k
        total += (isqrt(m) + 1) // 2
        k += 1
    print(total)

main()
```