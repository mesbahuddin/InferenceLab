<thinking>
Classic problem: choose k black balls (best k) and k white balls (best k) for each k from 0 to M. Sort B descending, take prefix sums of top k; sort W descending, take prefix sums of best k white. Answer = max over k of (bestB[k] + bestW[k]).

Wait, is it optimal to only consider equal counts? We need #black >= #white. Standard solution: for each k from 0 to M, sum of top k blacks + sum of top k whites (only positive contributions... actually taking top k of each; but maybe better to take more blacks than whites). Let's think: suppose we choose a blacks and b whites with a >= b. Claim: the optimal answer equals max over k of prefixB[k] + prefixW[k] where prefixB[k] is sum of top k black values (which may be negative). Hmm, is taking extra blacks not at top harmful? If a > b, then consider: given fixed b whites chosen, we should choose the top max(...)... Actually with a blacks and b whites, we could reduce blacks to b blacks (best b) if a > b, but that might lose value if extra blacks are positive. E.g., all blacks positive and M = 0. Then answer = sum of all blacks, but prefix approach with M=0 only considers k=0 → 0. Hmm, M >= 1 per constraints but M could be 1 and blacks all positive huge.

So general: for each k, we should consider prefixB[k] + prefixW[k], but also adding extra positive blacks. Actually the correct general solution: total = max over choosing a set with a >= b. Consider: sum of top-k blacks where we can also include all additional blacks with positive values. Let's define: sort B descending. Let f(k) = sum of top k. The best with exactly k whites and any number of blacks >= k: choose best k blacks at minimum plus additional positive blacks... Hmm, careful: we need a >= b = k. Best sum given exactly k whites = max over a>=k of prefixB[a] + prefixW[k]. Let's define g(k) = max_{a>=k} prefixB[a]. Then answer = max over k=0..M of g(k) + prefixW[k].

Actually g(k) = max over a>=k prefixB[a]. Note prefixB[a] = prefixB[k] + (sum of B_{k+1..a}). Since sorted descending, prefixB[a] for a >= k: the maximum is prefixB[k] plus sum of all positive elements among indices > k... no, since sorted descending, elements after k are non-increasing, so prefixB is maximized at a = last index where B_a > 0 (but at least k). So g(k) = max(prefixB[k], prefixB[k + (number of positive blacks after position k)]) = if k < P (count of positive blacks) then prefixB[P] else prefixB[k]... wait if all elements after k are positive, take all. So g(k) = prefixB[max(k, P)] where P = number of positive B's, but careful when k > ... Let's just compute: sort B descending, prefix sums, and g(k) = max_{a>=k} prefixB[a] which can be computed as suffix maximum of prefixB array. Similarly for white we want max over exactly... hmm for whites we want exactly k whites? Actually we want max over b <= a of prefixW[b] + prefixB[a]. Symmetric.

Simplest: answer = max over a from 0..N, b from 0..M, b <= a, of prefixB[a] + prefixW[b]. Since prefixW[b] is maximized... For fixed a, best b <= a: prefixW maximized at b = min(a, Q) where Q = number of positive whites? Because prefixW[b] as b increases adds non-increasing values (sorted descending), so prefixW is increasing while values positive then decreasing. Max over b <= a is prefixW[min(a, Q')] where Q' = index of max prefix. Actually compute suffix... let's just compute H[a] = max_{b <= a} prefixW[b] = prefix max array of prefixW. Then answer = max over a of prefixB[a] + H[a]. That's O(N log N).

Wait but we need b <= a; also both prefixW and prefixB indices range. Yes.

Let me verify with sample 3: B all negative: sorted descending: -31, -33, -36; prefixB: 0, -31, -64, -100. H[a] = max_{b<=a} prefixW[b]: W sorted descending: 28,27,24,12,12; prefixW: 0,28,55,79,91,103. H = 0,28,55,79,91. a=0: prefixB[0]=0 + H[0]=0 → 0. Max = 0. Correct.

Sample 1: B sorted: 8,5,3,-1; prefixB: 0,8,13,16,15. W sorted: 3,-2,-4; prefixW: 0,3,1,−3. H: 0,3,3,3. a=0:0; a=1: 8+3=11; a=2: 13+3=16; a=3: 16+3=19; a=4: 15+3=18. Max 19. Correct.

Sample 2: B: 5,-2,-5,-10; prefixB: 0,5,3,-2,-12. W: 8,4,1; prefixW: 0,8,12,13. H: 0,8,12,13. a=0:0; a=1: 5+8=13; a=2: 3+12=15; a=3: -2+13=11; a=4: -12+13=1. Max 15. Correct.

Code it with fast input.

Read input: first line N M, second line B, third line W.

Implementation:

import sys
data = sys.stdin.buffer.read().split()
n = int(data[0]); m = int(data[1])
B = list(map(int, data[2:2+n]))
W = list(map(int, data[2+n:2+n+m]))

Sort descending, compute prefix, prefix max of prefixW as array H of size m+1, then answer = max(prefixB[a] + H[a] for a in range(0, min(n,m)+1))? Wait a can range up to n but b <= a and b <= m; H[a] defined for a up to m. For a > m, H[m] is the max over all b. So answer = max over a in 0..n of prefixB[a] + H[min(a, m)].

Let me write:

B.sort(reverse=True)
W.sort(reverse=True)
ans = -inf
pb = 0
H = [0]*(m+1)
pw = 0
best_w = 0  # max prefixW so far
for b in range(m):
    pw += W[b]
    if pw > best_w: best_w = pw
    H[b+1] = best_w

Then loop a from 0 to n: pb accumulates; index = min(a, m); ans = max(ans, pb + H[index]).

That's O(n+m). Good.

Edge: careful with H indexing when m=... fine.

Write code.
</thinking>

## Approach

Let the black balls be sorted in descending order and the white balls likewise. If we take exactly the best `a` black balls and best `b` white balls (with `b ≤ a`), the sum is `prefixB[a] + prefixW[b]`.

Key observations:
- Since values are sorted descending, the prefix sums first increase (while positive) then decrease, so for a fixed `a`, the best `b ≤ a` is `max_{b ≤ a} prefixW[b]` — a prefix-max array of `prefixW`.
- Then the answer is `max over a of prefixB[a] + H[min(a, m)]` where `H` is that prefix-max array.

This handles cases like "M is small but many positive blacks" (we can take more blacks than whites) and "take nothing" (a = b = 0 gives 0).

Complexity: O((N+M) log(N+M)) due to sorting, O(N+M) for the scan.

Verification on samples:
- Sample 1: prefixB = [0,8,13,16,15], H = [0,3,3,3,3] → best a=3: 16+3 = 19 ✓
- Sample 2: prefixB = [0,5,3,-2,-12], H = [0,8,12,13,13] → best a=2: 3+12 = 15 ✓
- Sample 3: a=0 gives 0 ✓

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    m = int(data[1])
    B = list(map(int, data[2:2 + n]))
    W = list(map(int, data[2 + n:2 + n + m]))

    B.sort(reverse=True)
    W.sort(reverse=True)

    # H[b] = max_{0 <= t <= b} prefixW[t]
    H = [0] * (m + 1)
    pw = 0
    best_w = 0
    for i in range(m):
        pw += W[i]
        if pw > best_w:
            best_w = pw
        H[i + 1] = best_w

    ans = None
    pb = 0
    # a = 0 case
    ans = 0 + H[0]
    for a in range(1, n + 1):
        pb += B[a - 1]
        idx = a if a < m else m
        val = pb + H[idx]
        if val > ans:
            ans = val

    sys.stdout.write(str(ans) + "\n")

main()
```