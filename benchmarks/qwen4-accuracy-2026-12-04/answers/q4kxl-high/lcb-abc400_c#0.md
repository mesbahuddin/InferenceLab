<thinking>
We need to count X in [1,N] such that X = 2^a * b^2 with a,b positive integers.

So X = 2^a * b^2. Equivalently, write X = 2^k * m with m odd. Then X = 2^a * b^2 where b^2 = 2^(k-a) * m... Let's think: X's odd part must be a perfect square, and... Actually X = 2^a * b^2. Let b = 2^c * d with d odd. Then X = 2^(a+2c) * d^2. So X's odd part is d^2 (a perfect square), and the power of 2 in X is a+2c ≥ 1 (since a ≥ 1). So condition: odd part of X is a perfect square, and v_2(X) ≥ 1. Wait but a can be any positive integer, so a + 2c can be any value ≥ 1. So indeed condition: X = 2^e * d^2 with d odd, e ≥ 1.

So count = number of X in [1,N] with v_2(X) ≥ 1 and odd part a perfect square.

Count: for each e ≥ 1, count odd d with 2^e * d^2 ≤ N, i.e., d ≤ sqrt(N / 2^e), d odd, d ≥ 1. But careful: each X is counted once? X determined by (e, d) with d odd and e = v_2(X). Yes unique representation: X = 2^e * d^2 where d odd and e = v_2(X) — well, given X with odd part square = d^2 and e = v_2(X), the representation is unique. So counting pairs (e, d) with d odd, e≥1, 2^e d^2 ≤ N counts each X exactly once.

Number of odd numbers ≤ M is ceil(M/2) = (M+1)//2.

So count = sum over e≥1 with 2^e ≤ N of number of odd d ≤ sqrt(N // 2^e)... careful: need d^2 ≤ N / 2^e, i.e., d^2 * 2^e ≤ N, i.e., d ≤ floor(sqrt(N // 2^e))? Let's compute: condition d^2 ≤ N / 2^e ⟺ d^2 * 2^e ≤ N. Using integer: d ≤ isqrt(N // 2^e)? Let q = N // 2^e. Then d^2 ≤ N/2^e ⟺ d^2 ≤ floor(N/2^e) since d^2 integer. Yes. So d ≤ isqrt(q).

Number of odd ≤ K is (K+1)//2.

N up to 1e18, so e up to 60. Loop over e.

Check sample: N=20. e=1: q=10, isqrt=3, odd count = 2 (1,3) → 2*1=2, 2*9=18 ≤20 ok. e=2: q=5, isqrt=2, odd count=1 → 4*1=4. e=3: q=2, isqrt=1, count=1 → 8. e=4: q=1, isqrt=1, count 1 → 16. e=5: 32>20 stop. Total 2+1+1+1 = 5. ✓

Code:

import math
N = int(input())
ans = 0
e = 1
while (1 << e) <= N:
    q = N >> e
    k = math.isqrt(q)
    ans += (k+1)//2
    e += 1
print(ans)
</thinking>

## Analysis

Write X = 2^a · b². Factoring b = 2^c·d with d odd gives X = 2^(a+2c)·d².

So X is good ⟺ X = 2^e · d² where d is **odd** and e ≥ 1.

Moreover this representation is unique (e = v₂(X), d = odd part's square root). So the count equals the number of pairs (e, d) with e ≥ 1, d odd, and 2^e·d² ≤ N.

For each e with 2^e ≤ N: we need d² ≤ N / 2^e, i.e. d ≤ isqrt(N >> e) (since d² is an integer, d² ≤ N/2^e ⟺ d² ≤ ⌊N/2^e⌋). The number of odd d in [1, K] is (K+1)//2.

Check with N = 20:
- e=1: q=10, isqrt=3 → odds {1,3} = 2 (2, 18)
- e=2: q=5, isqrt=2 → 1 (4)
- e=3: q=2, isqrt=1 → 1 (8)
- e=4: q=1, isqrt=1 → 1 (16)

Total = 5 ✓

```python
import sys
import math

def main():
    data = sys.stdin.read().split()
    N = int(data[0])
    ans = 0
    e = 1
    while (1 << e) <= N:
        q = N >> e
        k = math.isqrt(q)
        ans += (k + 1) // 2
        e += 1
    print(ans)

main()
```