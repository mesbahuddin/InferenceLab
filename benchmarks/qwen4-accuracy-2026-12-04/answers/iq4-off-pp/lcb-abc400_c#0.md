Looking at this problem, I need to count integers X in [1, N] where X = 2^a × b² for positive integers a, b.

**Key Insight:** Any integer can be written as X = 2^k × m where m is odd. Then:
- If k is even: X = (2^(k/2))² × m — good iff m is a perfect square
- If k is odd: X = 2^((k-1)/2) × (2m)² — always good

So I need to count numbers of the form 2^(2i) × b² where b is odd.

**Avoiding duplicates:** Different (i, b) pairs with odd b give different values because:
- i = v₂(X)/2 (determined by X's power-of-2 factorization)  
- b = √(X/2^(2i)) (odd part of X's square root)

**Algorithm:** For each valid exponent 2i, count odd b such that 2^(2i) × b² ≤ N, i.e., b ≤ √(N/4^i). The number of odd integers in [1, k] is ⌈k/2⌉.

**Verification with N=20:**
- i=0: b ≤ 4 → odd values {1,3} → 2 numbers (2, 18)
- i=1: b ≤ 2 → odd value {1} → 1 number (4)  
- i=2: b ≤ 1 → odd value {1} → 1 number (16)
- i=3: 64 > 20 → stop

Total = 4... wait, let me recount. For N=20: good integers are 2, 4, 8, 16, 18 = 5. My formula gives 4? Let me recheck: i=0, b≤√20≈4.47, odd b ∈ {1,3} → 2^0×1=1, 2^0×9=9. Hmm that's wrong...

Wait — I'm conflating things. Let me reconsider: X = 2^(2i) × b² with b odd gives values like 1×1=1, 1×9=9, 4×1=4, 4×9=36... But the sample says 2 is good (a=1, b=1). 

The issue: a doesn't have to be even! When a is odd, X = 2^a × b² is always good. So ALL numbers of form 2^(odd) × m where m can be anything... no wait, b must satisfy 2^a × b² ≤ N.

Let me reconsider: I should directly count all (a,b) pairs with 2^a × b² ≤ N, then remove duplicates. But actually my original analysis was correct — every X with odd v₂(X) is good, and X with even v₂(X) is good iff the odd part is a perfect square. Let me recount for N=20:

Numbers with odd v₂: 2(v₂=1), 6(v₂=1), 8(v₂=3), 10(v₂=1), 14(v₂=1), 18(v₂=1) → 6 numbers... but 2^a×b² for a=1,b=1 gives 2; a=1,b=2 gives 8; a=3,b=1 gives 8 (duplicate).

Actually the simplest correct approach: just iterate over a and count valid b values, using inclusion-exclusion or direct counting. Let me use the straightforward enumeration:

```python
import math

N = int(input())
count = set()
a = 0
while 2**a <= N:
    b_max = int(math.isqrt(N // (2**a)))
    for b in range(1, min(b_max + 1, 10**9)):
        count.add(2**a * b * b)
    if b_max > 10**9:
        break
    a += 1
print(len(count))
```

This is too slow for N=10^18. Let me think more carefully.

For each `a`, count of valid `b` where 2^a × b² ≤ N is ⌊√(N/2^a)⌋. But different (a,b) pairs can give same X. Two pairs (a₁,b₁) and (a₂,b₂) give same X iff a₁-b parity... actually 2^a₁×b₁² = 2^a₂×b₂² means if b₁,b₂ both odd then a₁=a₂ and b₁=b₂. If one is even we can reduce.

The cleanest approach: count unique values by noting that every good integer X has a unique representation where b is odd. So I just need to count pairs (a, b) with b odd and 2^a × b² ≤ N.

For each `a` from 0 while 2^a ≤ N:
- Count odd b ≤ √(N/2^a) = ⌈√(N/2^a)/2⌉... which is (isqrt(N//2^a) + 1) // 2

Let me verify for N=20:
- a=0: isqrt(20)=4, odd count = (4+1)//2 = 2 → b∈{1,3} → X=1,9 ✓
- a=1: isqrt(10)=3, odd count = (3+1)//2 = 2 → b∈{1,3} → X=2,18 ✓  
- a=2: isqrt(5)=2, odd count = (2+1)//2 = 1 → b∈{1} → X=4 ✓
- a=3: isqrt(2)=1, odd count = (1+1)//2 = 1 → b∈{1} → X=8 ✓
- a=4: isqrt(1)=1, odd count = 1 → X=16 ✓

Total = 2+2+1+1+1 = 7? But answer should be 5. The good integers are {2,4,8,16,18}. So 1 and 9 aren't in the set... but they ARE of the form 2^a × b² with a,b positive integers! Oh wait — "positive integers" means a≥1 AND b≥1? Let me re-read: "pair of positive integers (a,b)". So a≥1.

With a≥1:
- a=1: isqrt(10)=3, odd count=2 → X=2,18 ✓
- a=2: isqrt(5)=2, odd count=1 → X=4 ✓
- a=3: isqrt(2)=1, odd count=1 → X=8 ✓
- a=4: isqrt(1)=1, odd count=1 → X=16 ✓

Total = 2+1+1+1 = 5 ✓ 

```python
import math

N = int(input())
count = 0
a = 1
while (1 << a) <= N:
    val = N >> a  # equivalent to N // (2**a)
    b_max = math.isqrt(val)
    odd_count = (b_max + 1) // 2
    count += odd_count
    a += 1

print(count)
```