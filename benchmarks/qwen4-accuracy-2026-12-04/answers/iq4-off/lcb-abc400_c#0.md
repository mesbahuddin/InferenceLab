Looking at this problem, I need to count integers X in [1, N] where X = 2^a × b² for positive integers a, b.

**Key Insight:** If X = 2^a × b², I can write b = 2^c × d where d is odd. Then X = 2^(a+2c) × d². So every good integer can be expressed as 2^k × d² where d is odd and k ≥ 0.

**Avoiding duplicates:** For a given odd d, the values 2^k × d² are all distinct for different k. But could 2^k₁ × d₁² = 2^k₂ × d₂² for different odd d₁, d₂? This would mean d₁²/d₂² = 2^(k₂-k₁), but since d₁ and d₂ are both odd, d₁²/d₂² is a ratio of odd numbers, which can never equal a power of 2 (unless d₁ = d₂). So there are no duplicates.

**Algorithm:** For each odd d from 1 to √N, count how many k ≥ 0 satisfy 2^k × d² ≤ N, which is ⌊log₂(N/d²)⌋ + 1.

**Verification with N=20:**
- d=1: 2^k ≤ 20 → k=0..4 → {1,2,4,8,16}
- d=3: 9×2^k ≤ 20 → k=0,1 → {9,18}  
- d=5: 25 > 20 → stop
- Total: 7? Wait, let me recheck... 1 = 2^0 × 1^2 is valid. The problem says "positive integers (a,b)" — but a can be 0 since 2^0 = 1 is valid.

Actually re-reading: the sample says good integers are {2, 4, 8, 16, 18}. So 1 is NOT counted, meaning a must be ≥ 1? Let me check: 1 = 2^0 × 1^2, but also 1 = 2^1 × (1/√2)²... No, b must be integer. Actually 1 = 2^0 × 1² works with a=0. But the sample excludes 1.

Wait — looking more carefully at the definition: "pair of positive integers (a,b)". If a must be a positive integer (≥ 1), then a ≥ 1. Let me verify: 2 = 2^1 × 1^2 ✓, 4 = 2^1 × (√2)²... no. 4 = 2^2 × 1^2 ✓. 18 = 2^1 × 3^2 ✓.

So a ≥ 1, meaning X must be divisible by 2. So I need 2^k × d² ≤ N where k ≥ 1 and d is odd.

For N=20: d=1: 2×1=2, 4×1=4, 8×1=8, 16×1=16 → 4 values. d=3: 2×9=18 → 1 value. Total = 5 ✓.

For each odd d, count k≥1 where 2^k ≤ N/d². That's ⌊log₂(N/d²)⌋ if N/d² ≥ 2, else 0.

```python
import math

N = int(input())
count = 0
d = 1
while d * d <= N:
    if d % 2 == 1:
        remaining = N // (d * d)
        if remaining >= 2:
            # count k >= 1 where 2^k <= remaining
            k = 0
            while (1 << (k + 1)) <= remaining:
                k += 1
            count += k  # k values: 2^1, 2^2, ..., 2^k
    d += 2
print(count)
```