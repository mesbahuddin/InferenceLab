<thinking>
We need to count X in [1,N] such that X = 2^a * b^2 with a,b positive integers.

Classic approach: write X = 2^k * m with m odd. Then X = 2^a b^2. Let's characterize: X good iff ... Let's think: X = 2^a * b^2. Write b = 2^c * d, d odd. Then X = 2^(a+2c) d^2. So X = 2^e * d^2 where d odd, e >= 1 (since a >= 1 and c >= 0, e = a+2c >= 1... actually a>=1, c>=0 so e>=1). Conversely, given X = 2^e * d^2 with d odd and e>=1, we can take a = 1 + (e-1 mod 2)? Hmm, need a positive. If e >= 1, write e = 1 + (e-1); if e-1 even, then a=1, b = 2^((e-1)/2) d. If e-1 odd... e-1 >= 1 means we could choose a = 3? Wait need e - a even and nonneg with a>=1. Take a = e if e odd, or a = 2 if e even (e>=2 since e>=1 and even => e>=2). So any e>=1 works. So X is good iff X = 2^e * (odd square) with e >= 1.

So counting: X such that X / (2^v) is an odd perfect square where v = v_2(X) — i.e., X = 2^v * s where s odd square. Equivalent: X good iff X = 2^e * d^2, d odd, e>=1.

Counting via inclusion-exclusion / Möbius-like: Standard solution: count numbers of form 2^a * b^2 with a>=1, b>=1, X<=N, counting distinct values.

Approach: The set S = {2^e d^2 : e>=1, d odd}. Count distinct values <= N.

Note 2^e d^2 with d odd: for a given odd square d^2, values are 2d^2, 4d^2, 8d^2, .... Distinct across different d since d odd square times power of 2: the odd part is d^2, so different d give different odd parts. So the count = sum over odd d with 2d^2 <= N of floor(log2(N/(2d^2))) + 1 = number of e>=1 with 2^e d^2 <= N.

So count = sum over odd d, d^2 <= N/2, of floor(log2(N/(2 d^2))) + 1.

Alternatively: count = sum_{e>=1} #{d odd : 2^e d^2 <= N} but that overcounts... wait no, each value corresponds to unique (e,d) since odd part determines d. So count = sum_{e>=1} (number of odd d with d^2 <= N/2^e) = sum_{e>=1} floor( (sqrt(N/2^e) - 1)/2 + 1 )... number of odd d <= M is floor((M+1)/2) where M = isqrt(N >> e)... careful: d odd, d^2 <= K where K = N // 2^e (since 2^e d^2 <= N iff d^2 <= floor(N/2^e)). Number of odd positive integers d with d <= isqrt(K) is (isqrt(K)+1)//2.

So total = sum over e from 1 while 2^e <= N of (isqrt(N >> e) + 1) // 2.

Check N=20: e=1: K=10, isqrt=3, (3+1)//2=2 → d=1,3 → values 2, 18. e=2: K=5, isqrt=2, (2+1)//2=1 → d=1 → 4. e=3: K=2, isqrt=1, (1+1)//2=1 → d=1 → 8. e=4: K=1, isqrt=1, 1 → 16. e=5: K=0, isqrt=0, 0. Total = 2+1+1+1 = 5. ✓

N=400: e=1: K=200, isqrt=14, (15)//2=7 → d=1,3,5,7,9,11,13 → 7. e=2: K=100, isqrt=10, 11//2=5 → d=1,3,5,7,9 → 5. e=3: K=50, isqrt=7, 8//2=4 → d=1,3,5,7. e=4: K=25, isqrt=5, 6//2=3 → 1,3,5. e=5: K=12, isqrt=3, 4//2=2 → 1,3. e=6: K=6, isqrt=2, 3//2=1. e=7: K=3, isqrt=1, 1. e=8: K=1, isqrt=1, 1. e=9: K=0. Sum=7+5+4+3+2+1+1+1=24 ✓

Great.

Code:

N = int(input())
total = 0
e = 1
while (1 << e) <= N:
    K = N >> e
    total += (isqrt(K) + 1)//2
    e += 1
print(total)

Note isqrt: use math.isqrt (Python 3.8+). Fine.

Edge: N=1: (1<<1)=2 > 1, total=0. Correct, since 1 = 2^a b^2 requires a>=1 so min is 2.

Actually wait — is 1 good? X = 2^a * b^2 with a positive integer, so X >= 2. So 0 is correct.

Let me write it with sys.stdin.
</thinking>

## Approach

**Key characterization:** Write $X = 2^v \cdot m$ with $m$ odd ($v = v_2(X)$).

If $X = 2^a b^2$ with $a \ge 1$, write $b = 2^c d$ with $d$ odd, so $X = 2^{a+2c} d^2$. Hence every good integer can be written as $2^e d^2$ with $d$ odd and $e = a + 2c \ge 1$.

Conversely, if $X = 2^e d^2$ with $d$ odd and $e \ge 1$, pick $a = e$ if $e$ is odd, or $a = 2$ if $e$ is even (then $e \ge 2$), giving a valid representation.

So: **$X$ is good $\iff$ its odd part is an odd perfect square and $v_2(X) \ge 1$.**

**Counting:** Each good number has a unique representation $2^e d^2$ ($d$ odd, $e \ge 1$) because the odd part $d^2$ determines $d$, and then $e$ is determined. So there's no double counting, and

$$\text{answer} = \sum_{e \ge 1} \#\{d \text{ odd} : 2^e d^2 \le N\} = \sum_{e \ge 1} \left\lfloor \frac{\lfloor\sqrt{\lfloor N/2^e\rfloor}\rfloor + 1}{2} \right\rfloor$$

Verification on $N=20$: $e=1:\lfloor(\lfloor\sqrt{10}\rfloor+1)/2\rfloor=2$; $e=2:1$; $e=3:1$; $e=4:1$; total $5$ ✓. On $N=400$: $7+5+4+3+2+1+1+1=24$ ✓.

Complexity: $O(\log N)$.

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    N = int(data[0])
    total = 0
    e = 1
    while (1 << e) <= N:
        K = N >> e
        total += (isqrt(K) + 1) // 2
        e += 1
    print(total)

main()
```