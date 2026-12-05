<thinking>
Classic: sort black descending, take all positive black balls. Then sort white descending. We need to decide how many white balls to take, k, and we must have at least k black balls chosen. Strategy: for each k from 0 to M, the best is: take top k white balls (if positive) plus we need k black balls — take the largest k black balls. Standard approach:

Sort B descending, take all positive ones (or take all with B_i > 0). Then greedily: consider adding white balls one at a time; each time we add a white ball (only if W_j > 0), we must also add a black ball — the smallest black ball not yet used, but if we already have a surplus... Let's think.

Standard solution: Let sumB = sum of positive B's. Answer starts at sumB with count = number of positives = c. Now consider pairs: for white sorted descending W_1 >= W_2 >= ..., adding k white balls requires k black balls. Actually the known solution: pair the largest white with the smallest positive black... Hmm.

Let me think more carefully with a clean approach.

We choose a set S of black balls and T of white balls with |T| <= |S|, maximize sum.

Equivalently, we choose k = |T|, and best |S| with |S| >= k is: take top max(k, all positive blacks)... Actually for a given k, best sum = sum of top max(k, ...) hmm: For a given k, we need |S| >= k; best is: take all positive blacks plus if k > number of positives... no, take top k' blacks where k' = max(k, #{B_i > 0}). Sum of top k' blacks (since taking more positives only helps). Actually optimal for fixed k: take the best set of blacks with size >= k: that's take top m blacks where m = max(k, number of positive blacks)? Not exactly — if k <= number of positives, taking all positives is best (size = number of positives >= k). If k > number of positives, take top k blacks.

So answer = max over k in [0, M] of (sum of top max(k, c) blacks) + (sum of top k whites), where c = #{B_i > 0}. Note we should only take positive whites too but the formula sum of top k whites includes possibly negatives; but the max over k handles it (k=0 gives at least sum of positives blacks >= 0... well, sum of top c blacks = sum of positives which could be... it's >= 0 since positives, and c could be 0 giving 0).

To compute efficiently: sort B desc, prefix sums PB. Sort W desc. For k from 0 to M: value = PB[max(k,c)] + PW[k]. We need max over k, but k can go to M up to 2e5, so just loop. That's O(N log N + M log M + M). Fine.

But careful: sum of top k whites when k > M is not allowed. k <= M. Good.

Let's just implement: 
- read N, M, B list, W list.
- sort B descending, prefix sums.
- c = count of B_i > 0.
- sort W descending, prefix sums.
- ans = max over k in 0..M of P[max(k,c)] + PW[k].

Note P indices up to N; max(k,c) <= max(M, N) — but if k > N, then max(k,c) = k > N which is impossible. But we need |S| >= k with |S| <= N, so k must be <= N. So limit k <= min(M, N). Also k can't exceed N. So loop k from 0 to min(M,N).

Let me verify sample 1: B = [8,5,3,-1] sorted desc: 8,5,3,-1, prefix: 0,8,13,16,15. c = 3. W = [3,-2,-4] sorted desc: 3,-2,-4; PW: 0,3,1, -3. min(M,N)=3.
k=0: P[3]=16 + 0 = 16.
k=1: P[3]=16 + 3 = 19. ✓
k=2: P[3]=16+1=17.
k=3: P[3]=16 + (-3) = 13.
Max = 19. Correct.

Sample 2: B sorted desc: 5,-2,-5,-10; prefix 0,5,3,-2,-12. c=1. W: 8,4,1; PW: 0,8,12,13. min=3.
k=0: P[1]=5 → 5.
k=1: P[1]=5+8=13.
k=2: P[2]=3+12=15. ✓
k=3: P[3]=-2+13=11.
Max 15. Correct.

Sample 3: B: -31,-33,-36; prefix 0,-31,-64,-100. c=0. W: 28,27,24,12,12; PW 0,28,55,79,91,103. min(3,5)=3.
k=0: P[0]=0.
k=1: P[1]=-31+28=-3.
k=2: P[2]=-64+55=-9.
k=3: P[3]=-100+79=-21.
Max 0. Correct.

Fast input reading with sys.stdin.

Write code.
</thinking>

## Analysis

For a fixed number `k` of white balls chosen, the best black-ball set is:
- if `k ≤ c` (where `c` = number of positive black balls): take all positive blacks
- if `k > c`: take the top `k` blacks

So with `PB` = prefix sums of blacks sorted descending, and `PW` = prefix sums of whites sorted descending, the answer is:

```
max over k in [0, min(N,M)] of  PB[max(k,c)] + PW[k]
```

This is O(N log N + M log M).

Verification on samples:
- Sample 1: sorted B = [8,5,3,-1], c=3, PW = [0,3,1,-3] → best k=1 gives 16+3=19 ✓
- Sample 2: c=1, k=2 gives PB[2]=3 + PW[2]=12 = 15 ✓
- Sample 3: k=0 gives 0 ✓

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    m = int(data[idx]); idx += 1
    B = data[idx:idx + n]
    idx += n
    W = data[idx:idx + m]
    idx += m

    B = list(map(int, B))
    W = list(map(int, W))

    B.sort(reverse=True)
    W.sort(reverse=True)

    # prefix sums for B
    PB = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += B[i]
        PB[i + 1] = s

    c = 0
    for i in range(n):
        if B[i] > 0:
            c += 1
        else:
            break

    lim = min(n, m)
    best = -10**30
    # k = 0 case included in loop
    for k in range(0, lim + 1):
        ws = 0
        for j in range(k):
            ws += W[j]
        bk = k if k > c else c
        val = PB[bk] + ws
        if val > best:
            best = val
    # also consider k = 0 explicitly (already covered by loop start)
    sys.stdout.write(str(best) + "\n")

main()
```

Wait — the inner loop over whites makes it O(M²). Let me fix that with prefix sums:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    B = list(map(int, data[2:2 + n]))
    W = list(map(int, data[2 + n:2 + n + m]))

    B.sort(reverse=True)
    W.sort(reverse=True)

    PB = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += B[i]
        PB[i + 1] = s

    PW = [0] * (m + 1)
    s = 0
    for j in range(m):
        s += W[j]
        PW[j + 1] = s

    c = 0
    while c < n and B[c] > 0:
        c += 1

    lim = min(n, m)
    best = -10**30
    for k in range(0, lim + 1):
        bk = k if k > c else c
        val = PB[bk] + PW[k]
        if val > best:
            best = val

    sys.stdout.write(str(best) + "\n")

main()
```

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    B = list(map(int, data[2:2 + n]))
    W = list(map(int, data[2 + n:2 + n + m]))

    B.sort(reverse=True)
    W.sort(reverse=True)

    PB = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += B[i]
        PB[i + 1] = s

    PW = [0] * (m + 1)
    s = 0
    for j in range(m):
        s += W[j]
        PW[j + 1] = s

    c = 0
    while c < n and B[c] > 0:
        c += 1

    lim = min(n, m)
    best = -10**30
    for k in range(0, lim + 1):
        bk = k if k > c else c
        val = PB[bk] + PW[k]
        if val > best:
            best = val

    sys.stdout.write(str(best) + "\n")

main()
```