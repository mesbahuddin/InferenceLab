<thinking>
Classic: sort B descending, sort W descending. For each k from 0..M, take top k white balls and top (k + something) black... Actually standard approach: choose k white balls (top k of W) and top k black balls... wait we need black count >= white count. Take best strategy: for each k (number of white balls chosen, 0..M), take the top k white balls, and we need at least k black balls. The best is to take all black balls with positive value... Hmm, let's think.

Standard solution: sort W descending, take prefix sums. Sort B descending. For a fixed number of chosen white balls k, we take top k whites, and we should take all black balls with positive value (since blacks don't need matching count beyond >= k, and adding positive blacks helps). But we need black count >= k. If the number of positive blacks P >= k... not necessarily; if P < k then we need to add some non-positive blacks. Hmm.

Alternative standard approach: Sort B descending, sort W descending. Answer = max over k of (sum of top (N - M + k)? Hmm.

Let me think properly. Let's decide number of white balls w chosen and black balls b >= w. Given w, the best is to pick top w whites (but only if sum contributes positively—but actually we must pick exactly w whites? No, we choose w as the number chosen; we should choose the best set). Better: enumerate w = number of white balls. Choose top w whites W1..Ww sorted descending. For blacks: need at least w blacks chosen; choose blacks to maximize sum. Sort B descending: B1>=B2>=...>=BN. The maximum sum with at least w chosen: take the top max(w, P) where P = number of positives? Actually we need to choose at least w blacks, and to maximize sum, take a set S with |S| >= w maximizing sum. If w <= P (number of positive blacks), take all positive blacks: sum = positive sum. But |positive| = P >= w ok. If w > P, we must include negatives: take top w blacks (which includes P positives and (w-P) largest non-positives).

Hmm, but careful: if w > P, we take top w blacks. That's sum of B1..Bw.

So answer = max over w in 0..M of (prefixW[w] + f(w)) where f(w) = posSum if w <= P else prefixB[w], with constraint w <= N (if w > N, infeasible since need at least w blacks). Actually w <= N required.

Wait, but is it correct that we should take top w whites? For fixed w, yes, whites are independent given count w... but hold on — we're maximizing over w; if some white is negative, we'd take w smaller. The max over w covers it.

Also need w <= min(M, N).

Let me verify sample 3: B = -36,-33,-31 sorted desc: -31,-33,-36. P=0, posSum=0. W desc: 28,27,24,12,12. w=0: f(0)=posSum=0 (since 0<=P=0), prefixW[0]=0, total 0. Correct.

Sample 1: B desc: 8,5,3,-1. P=3, posSum=16. W desc: 3,-2,-4. w=0: 16. w=1: 3+16=19 (w=1<=P=3). w=2: 3-2+16=17. w=3: -3+16=13. Max=19. Correct.

Sample 2: B desc: 5,-2,-5,-10. P=1, posSum=5. W desc: 8,4,1. w=0: 5. w=1: 8+5=13. w=2: 12+ f(2): 2>P=1 so prefixB[2]=5-2=3 → 15. w=3: 13 + prefixB[3]=5-2-5=-2 → 11. Max 15. Correct.

Great.

Implement with fast IO.

Code:

import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    B = list(map(int, data[2:2+n]))
    W = list(map(int, data[2+n:2+n+m]))
    B.sort(reverse=True)
    W.sort(reverse=True)
    # prefix sums
    best = -inf
    posSum = sum(x for x in B if x>0)
    # prefix B
    pb = 0; prefixB = [0]*(n+1)... memory ok for 2e5.
    
Simpler: iterate w from 0 to min(M,N):
compute prefixW incrementally, and prefixB incrementally.

pb = 0
pw = 0
best = posSum if 0 <= P (w=0 case: f(0) = posSum since 0 <= P always)
for w in 1..min(M,N):
    pw += W[w-1]
    pb += B[w-1]
    f = posSum if w <= P else pb
    best = max(best, pw+f)

Output best.

Edge: N < M handled by min.

Done.
</thinking>

## Analysis

Let's fix the number of white balls chosen, say $w$ ($0 \le w \le \min(N,M)$, since we need at least $w$ black balls).

- For a fixed $w$, the best whites are the $w$ largest white balls (sort $W$ descending, take prefix).
- For blacks, we must choose **at least** $w$ balls, and to maximize the sum:
  - If $w \le P$ where $P$ = number of strictly positive black balls: take **all** positive blacks → sum $= \text{posSum}$.
  - If $w > P$: we're forced to include non-positives, so take the top $w$ blacks (sorted descending) → prefix sum.

Then answer = $\max_w (\text{prefixW}[w] + f(w))$, which includes $w=0$ giving $\text{posSum} \ge 0$ (choosing nothing gives 0, and posSum covers the case of picking all positives with 0 whites).

Verified against samples: 19, 15, 0. Complexity $O((N+M)\log(N+M))$.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    B = list(map(int, data[2:2 + n]))
    W = list(map(int, data[2 + n:2 + n + m]))

    B.sort(reverse=True)
    W.sort(reverse=True)

    posSum = 0
    P = 0
    for x in B:
        if x > 0:
            posSum += x
            P += 1
        else:
            break

    best = posSum  # w = 0 case (>= 0 always, covers choosing nothing)

    lim = n if n < m else m
    pw = 0
    pb = 0
    for w in range(1, lim + 1):
        pw += W[w - 1]
        pb += B[w - 1]
        f = posSum if w <= P else pb
        cur = pw + f
        if cur > best:
            best = cur

    sys.stdout.write(str(best) + "\n")

main()
```