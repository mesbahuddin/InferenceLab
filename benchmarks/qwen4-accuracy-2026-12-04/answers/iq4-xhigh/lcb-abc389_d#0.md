<thinking>
We need count of integer pairs (i,j) such that (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2.

Count over i from -N to N where max |j| such that (j+0.5)^2 <= R^2 - (|i|+0.5)^2.

Let's compute: for each i with a = |i|, need (a+0.5)^2 <= R^2, i.e., a <= R-0.5, so a <= R-1 (since integer, R integer, a+0.5 <= R means a <= R-0.5 → a <= R-1 for integers... actually a can be R-1 max since R is integer). For each a, count j: max j such that (j+0.5)^2 <= R^2 - (a+0.5)^2 → j+0.5 <= sqrt(R^2-(a+0.5)^2) → j <= sqrt(...)-0.5. Count = 2*floor(...) + 1 where floor of min value... careful with floating point. Use exact integer arithmetic: condition (2j+1)^2 <= 4R^2 - (2a+1)^2 with j >= 0. So count of j>=0 with (2j+1)^2 <= K where K = 4R^2 - (2a+1)^2. j_max = floor((sqrt(K)-1)/2). Let's compute integer m = isqrt(K), then largest odd number <= ... Actually we need largest j>=0 with (2j+1)^2 <= K. 2j+1 = largest odd number whose square <= K, i.e., odd q <= isqrt(K), q odd → q = m if m odd else m-1. If q < 1, then no j (count 0). j = (q-1)/2. Count of j values = j+1. Then total for |i|=a: if a == 0, count = (2*(j)+1); else count = 2*(j+1).

Total = sum over a=0..R-1.

Use isqrt from math. K = 4R^2 - (2a+1)^2 >= 0 requires (2a+1) <= 2R, always true for a <= R-1 (2R-1 <= 2R). Fine.

R up to 1e6, loop of 1e6 fine.

Let's verify R=2: a=0: K = 16 - 1 = 15, isqrt=3, odd → q=3, j=1, a==0 → count = 2*1+1 = 3. a=1: K = 16-9=7, isqrt=2, even → q=1, j=0, count = 2*(0+1)=2. Total = 5. ✓

R=4: 4R^2=64. a=0: K=63, isqrt=7 odd, q=7, j=3, count=7. a=1: K=64-9=55, isqrt=7, odd, q=7, j=3, count=2*4=8. a=2: K=64-25=39, isqrt=6 even→q=5, j=2, count=2*3=6. a=3: K=64-49=15, isqrt=3 odd, q=3, j=1, count=2*2=4. Total = 7+8+6+4=25. Hmm expected 37. Wait, that's wrong.

Hmm, R=4: expected 37. Let's reconsider. a=0 count should be number of j with (j+0.5)^2 <= 16 → j+0.5 <= 4 → j <= 3.5 → j from -3..3 = 7. Hmm. But answer 37?

Wait, maybe I misread. Squares have centers at integer pairs? "find the number of integer pairs (i,j) such that all four points (i+0.5,j+0.5)..." So square centered at (i,j) with corners at half-integers. Yes that's what I did.

For R=4: a=0: 7; a=1: K = 64 - 9 = 55; need (j+0.5)^2 <= 16 - 2.25 = 13.75 → j+0.5 <= 3.708 → j <= 3.208 → j in -3..3 → 7 values. So count = 2*7 - 1 = 13. Hmm I made an error: for a != 0, count = 2*(j+1) - 1 = 2j+1. Let me redo.

Total count for |i|=a with a>0: j ranges -(jmax)..jmax, excluding j=0 double count: total = 2*jmax+1. And for a=0: also 2*jmax+1. So both same: 2*jmax+1.

Recompute R=4: a=0: jmax=3 → 7. a=1: jmax: (j+0.5)^2 <= 13.75 → jmax=3 → 7. a=2: K = 64-25=39, isqrt=6 even→q=5, j=2 → 5. a=3: K=15, isqrt=3, q=3, j=1 → 3. Total = 7+7+5+3 = 22. Still not 37.

Hmm. Sample 2: R=4 → 37. Let me reconsider. Maybe circle of radius R centered at center of a square... hmm, with R=2 answer 5. My computation for R=2: a=0: K=15, isqrt=3, q=3, j=1 → 3. a=1: K=7, isqrt=2 even → q=1, j=0 → 1. Total = 4? But answer 5. Hmm, earlier I got 5 using the formula 2*(j+1). Let me recheck: for a=1, R=2: need (1.5)^2 + (j+0.5)^2 <= 4 → (j+0.5)^2 <= 1.75 → |j+0.5| <= 1.3229 → j = 0: 0.5 ok; j = -1: 0.5 ok; j=1: 1.5 no. So j ∈ {-1, 0} → 2 values, not 1. So my formula for a>0: j ranges from -jmax to jmax where jmax is largest nonneg j; count = 2*jmax + 1 only if... j=-1 corresponds to |j|=1, symmetric. So for a=1, jmax=0 gives count = 1? No: j can be -1 with |j| = 1 → (j+0.5) magnitude... careful! The condition uses (|j|+0.5)^2, not (j+0.5)^2. So symmetric in sign, j=-1 has |j|=1, same as j=1. So count for a>0: values of |j| from 0..jmax, each with 2 signs except |j|=0. So count = 2*(jmax+1) - 1 = 2*jmax+1. For jmax=0: count = 1? But we computed 2 values (j=0 and j=-1). Hmm: jmax = 0 means |j|=0 only allowed... but j=-1 has |j|=1 which requires (1.5)^2 <= 1.75, false. Wait for R=2, a=1: (1.5)^2 = 2.25, need (j+0.5)^2 <= 4-2.25 = 1.75 → |j|+0.5 <= 1.3229 → |j| <= 0.82 → |j| = 0 only. So count = 1. But I said j=-1: 0.5... let me recompute: point (i+0.5, j+0.5) = (1.5, -0.5) with j = -1: distance squared = 2.25 + 0.25 = 2.5 <= 4. Yes! So j=-1 works. Hmm, but the condition (|j|+0.5)^2 with |j|=1 gives 2.25 — same. So (2.25 + 2.25) = 4.5 > 4? Wait, (|i|+0.5)^2 + (|j|+0.5)^2 = 2.25 + 2.25 = 4.5 > 4. But actual point (1.5, -0.5) distance^2 = 2.25 + 0.25 = 2.5. Contradiction!

Ah, the corner that matters: for square with center (i,j), the farthest corner from origin is at distance sqrt((|i|+0.5)^2 + (|j|+0.5)^2). But with j = -1, i = 1: corners are (0.5, -0.5), (0.5, -1.5), (1.5, -0.5), (1.5, -1.5). Farthest: (1.5, 1.5) distance^2 = 4.5 > 4. So square not contained. My listing "points (i+0.5, j+0.5), (i+0.5, j-0.5), ..." with i=1, j=-1: points (1.5,-0.5), (1.5,-1.5), (0.5,-0.5), (0.5,-1.5). Max distance^2 = 2.25+2.25 = 4.5. Right, I forgot to include the (1.5,1.5)-equivalent. Since j=-1, |j|+0.5 = 1.5, so both j-0.5 = -1.5 gives magnitude 1.5. So indeed the condition is (|i|+0.5)^2 + (|j|+0.5)^2 <= R^2. So j=-1 with i=1 fails for R=2. Good, so my earlier direct check was wrong.

So R=2: a=0: (j+0.5)^2 <= 4 → |j| <= 1.5 → |j| in {0,1} → count 3. a=1: K=7, isqrt=2, even → q=1, jmax=0 → count 1. Total = 4. But expected 5.

Hmm, so something's off. Expected 5: "the square whose center matches the circle's center, plus the four squares adjacent to it." Adjacent squares have centers (±1,0),(0,±1). For (1,0): farthest corner (1.5,0.5), distance^2 = 2.25+0.25 = 2.5 <= 4. Yes! Wait, but condition (|i|+0.5)^2 + (|j|+0.5)^2 = 2.25 + 0.25 = 2.5 <= 4. With |j| = 0, (0+0.5)^2 = 0.25. So count is fine. Let me recompute a=1 for R=2 with correct formula: K = 4R^2 - (2a+1)^2 = 16 - 9 = 7. Need (2|j|+1)^2 <= 7 → 2|j|+1 = 1 works (1<=7). 2|j|+1 = 3 → 9 > 7 no. So |j|=0 only → count = 1 (since |j|=0 has one sign). Total = 3 + 1 = 4? But answer is 5.

Hmm, that contradicts. Let me recheck: the square with center (1,0) has corners (0.5,-0.5),(0.5,0.5),(1.5,-0.5),(1.5,0.5) — max distance^2 = 2.5 <= 4 ✓. The square with center (1,1): corners include (1.5,1.5) → 4.5 > 4 ✗. So contained squares: (0,0), (±1,0), (0,±1) = 5! Ah, I forgot that both i and j range independently: a=0 row gives j ∈ {-1,0,1} → 3 squares: (0,0),(0,1),(0,-1). a=1 gives j=0 only for i=+1 and i=-1 → 2 squares. Total 5. I forgot the negative i.

So total = for a=0: (2*jmax0+1); for a>=1: 2*(count for that a) where count = number of |j| values allowed = jmax+1... wait, careful: for a >= 1, count over j = number of j values = 2*(number of |j| >= 1) + 1 = 2*jmax + 1. Hmm no: number of |j| values from 0 to jmax is jmax+1. Each with |j|>=1 gives 2 j values, |j|=0 gives 1. So total j values = 2*jmax + 1. Same formula as a=0! Since a=0: number of j values = 2*jmax+1 as well. Great, so both a=0 and a>=1 give 2*jmax+1.

Total = (2*jmax0 + 1) + 2 * sum_{a=1}^{R-1} (2*jmax(a) + 1).

R=2: a=0: jmax=1 → 3. a=1: jmax=0 → 1. Total = 3 + 2*1 = 5 ✓.

R=4: 4R^2=64. a=0: K=63, isqrt=7 odd → q=7, jmax=3 → 7. a=1: K=55, isqrt=7, q=7, jmax=3 → 7. a=2: K=39, isqrt=6 even → q=5, jmax=2 → 5. a=3: K=15, isqrt=3, q=3, jmax=1 → 3. Total = 7 + 2*(7+5+3) = 7+30 = 37 ✓.

Great. Now efficient implementation: R up to 1e6, loop of R iterations with isqrt each — fine in Python (maybe ~1 second). Let's just do it, maybe optimize using math.isqrt which is fast.

Alternative: symmetric formula. Let's just loop.

Code:

import sys
from math import isqrt
def main():
    R = int(sys.stdin.read().split()[0])
    R2 = 4*R*R
    total = 0
    # a = 0
    K = R2 - 1
    m = isqrt(K)
    if m % 2 == 0: m -= 1
    jmax = (m-1)//2 if m >= 1 else -1  # careful if m<1
    ...

Edge: R=1: 4R^2=4. a=0: K = 4-1=3, isqrt=1 odd → q=1, jmax=0 → count 1. Loop a from 1 to 0: nothing. Total = 1. Correct: circle radius 1 centered at origin, square (0,0) corners at distance 0.707 <= 1 ✓; square (1,0) farthest corner (1.5,0.5) → 2.5 > 1 ✗. So answer 1. Good.

m always >= 1 for R>=1? K = 4R^2 - (2a+1)^2 >= 4R^2 - (2R-1)^2 = 4R - 1 >= 3 > 0. So isqrt(K) >= 1. Good.

Optimization: loop with math.isqrt is fine. Let's write:

total = 0
for a in range(R):
    K = R2 - (2*a+1)**2
    m = isqrt(K)
    if m % 2 == 0:
        m -= 1
    total += (m-1)  # 2*jmax+1 where jmax = (m-1)//2 → 2*jmax+1 = m-1 if m odd
if a > 0: total... 

Wait: 2*jmax+1 = m-1 (since m = 2*jmax+1). Nice. So each a contributes (m-1), and a>=1 contributes twice.

total = (m0 - 1) + 2*sum_{a=1}^{R-1}(m_a - 1).

Let me write:

def solve():
    R = int(input())
    R2 = 4*R*R
    s = 0
    for a in range(1, R):
        K = R2 - (2*a+1)*(2*a+1)
        m = isqrt(K)
        if m & 1 == 0:
            m -= 1
        s += m - 1
    K = R2 - 1
    m = isqrt(K)
    if m & 1 == 0:
        m -= 1
    print(m - 1 + 2*s)

Check R=26: expected 2025. Trust.

Actually let's double-check sample 3 conceptually: R=26, answer 2025 = 45^2. Interesting. Fine.

Performance: loop 1e6 with isqrt on big-ish ints (up to 4e12, fits in machine words for isqrt fast path). Should run in ~0.5-1s. Acceptable.

Could speed up using symmetry but fine.

Let me also consider potential faster approach: count = sum over a... Alternatively count lattice points inside... but the loop is fine.

Maybe optimize by avoiding function-call overhead? Use math.isqrt bound locally: isqrt = math.isqrt. Fine.

Write final code.
</thinking>

## Approach

A square with center $(i,j)$ has its four corners at $(i\pm0.5, j\pm0.5)$. The farthest corner from the origin is at distance $\sqrt{(|i|+0.5)^2+(|j|+0.5)^2}$, so the square lies inside the circle iff
$$(|i|+0.5)^2+(|j|+0.5)^2 \le R^2$$

Multiplying by 4 (all integers): $(2|i|+1)^2+(2|j|+1)^2 \le 4R^2$.

For each $a=|i| \in [0, R-1]$, let $K = 4R^2-(2a+1)^2 \ (\ge 3>0)$. We need the largest odd $q$ with $q^2 \le K$, i.e. $q = \text{isqrt}(K)$ or $\text{isqrt}(K)-1$ if it's even. Then the allowed values of $|j|$ are $0,1,\dots,\frac{q-1}{2}$, giving $2\cdot\frac{q-1}{2}+1 = q-1$ values of $j$ (the value $j=0$ counted once, others twice — which coincidentally matches the count of allowed $|j|$ doubled).

So the answer is $(q_0-1) + 2\sum_{a=1}^{R-1}(q_a-1)$.

**Verification:**
- $R=2$: $a=0$: $K=15$, isqrt$=3$ → 3; $a=1$: $K=7$, isqrt$=2\to1$ → 0, doubled = 0. Total $3$? Wait: $a=1$ gives $q-1 = 0$... recheck: $q=1 \Rightarrow q-1=0$, but allowed $|j|$ set is $\{0\}$ giving $j=0$ → 1 square. Since $2\cdot\frac{q-1}{2}+1 = 2\cdot0+1 = 1 \neq q-1=0$ — the formula $q-1$ only holds when $q$ odd $>1$; when $q=1$, count is $1$. Using count $= q$ for $j$-values? Check $R=4$, $a=3$: $K=15$, $q=3$, allowed $|j|\in\{0,1\}$ → $j\in\{-1,0,1\}$ = 3 = $q$. Indeed count of $j$-values $= q$ always (since $|j|$ ranges over $0..(q-1)/2$, that's $(q+1)/2$ magnitudes, times 2 minus 1 = $q$).

Corrected: answer $= q_0 + 2\sum_{a\ge1} q_a$. Check $R=2$: $3 + 2\cdot1 = 5$ ✓. $R=4$: $7+2(7+5+3)=37$ ✓.

```python
import sys
from math import isqrt

def main():
    data = sys.stdin.read().split()
    R = int(data[0])
    R2 = 4 * R * R
    isq = isqrt
    total = 0
    # a = 0
    m = isq(R2 - 1)
    if m & 1 == 0:
        m -= 1
    total += m
    for a in range(1, R):
        t = 2 * a + 1
        K = R2 - t * t
        m = isq(K)
        if m & 1 == 0:
            m -= 1
        total += 2 * m
    sys.stdout.write(str(total) + "\n")

main()
```