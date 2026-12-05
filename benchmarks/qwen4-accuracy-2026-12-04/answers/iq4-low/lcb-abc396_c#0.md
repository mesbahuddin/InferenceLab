<thinking>
Classic: sort black descending, take all positive. Sort white descending. Pair largest blacks with whites... Standard solution: sort B descending, take all positive B's, sum. Then sort W descending, and for i in 1..M, need to add W_i and remove smallest chosen... Standard approach: answer = max over k of (sum of top k blacks ... ) Let me think.

Standard known solution (ABC 137? Actually AtCoder ABC "Ball and ..."?). Approach: Sort B descending, sort W descending. Answer = max over choosing k white balls (top k whites? no—whites chosen should be the best ones, but not necessarily top k... actually if you choose k whites, you'd choose the top k whites? Not necessarily since we might want... Hmm, actually if we choose exactly k whites, taking the largest k whites is optimal for the white part given we need at least... but pairing condition involves blacks: we need at least k blacks. Actually condition: number of blacks chosen >= number of whites chosen. So given k whites chosen (top k whites sum), we need at least k blacks chosen, best being top k blacks (if sum positive... we need at least k blacks; choose best set of size >= k with size >= k: that's max over j>=k of sum of top j blacks. But we can simply add positive top-k blacks... hmm, more precisely: for a fixed k, choose top k whites (sum S_w(k)), and choose max over j>=k of prefix sums of blacks sorted desc. Since we can add more blacks, the best j is the first index where prefix sum drops. Actually simply: total = prefixB(j) for j from k up to N, take max. Then also consider k=0 which allows any number of blacks.

Simpler approach: greedy: sort all B descending, sort all W descending. Take all positive blacks. Then for each white in descending order, add it, and if count violation, remove smallest black chosen... Let's use the standard: answer = max over k in [0, min(N,M)] of (maxPrefixB(k) + prefixW(k)) where prefixB(k) = max over j>=k prefixB(j) computed as suffix max.

Let's verify with sample 3: N=3, M=5, blacks all negative, whites positive. k=0: maxPrefixB(0) = max over j>=0 of prefix sums including empty = 0. prefixW(0)=0 → 0. Good.

Sample 1: B sorted desc: 8,5,3,-1 → prefix: 8,13,16,15. suffix max from k: k=0→16, k=1→16, k=2→16, k=3→16? j>=3: prefix sums 16,15 → max 16. W sorted desc: 3,-2,-4 → prefix: 3,1,0,-4... k=0→0, k=1→3, k=2→1, k=3→0. k=1: 16+3=19 ✓.

Wait, but is it always optimal to choose top-k whites when choosing k whites? Since we must choose at least k blacks, and whites independent of which blacks... yes for fixed count k, whites should be the largest k, blacks: the best j>=k. Correct.

Compute suffix max of prefixB efficiently.

Code:

import sys
def main():
    data = sys.stdin.read().split()
    n=int(data[0]); m=int(data[1])
    B=list(map(int,data[2:2+n]))
    W=list(map(int,data[2+n:2+n+m]))
    B.sort(reverse=True); W.sort(reverse=True)
    preB=[0]*(n+1)
    for i in range(n): preB[i+1]=preB[i]+B[i]
    sufB=[0]*(n+2)
    sufB[n]=preB[n]
    for i in range(n-1,-1,-1): sufB[i]=max(sufB[i+1],preB[i])
    ans=0
    sw=0
    kmax=min(n,m)
    for k in range(0,kmax+1):
        if k>0: sw+=W[k-1]
        val=sufB[k]+sw
        if val>ans: ans=val
    print(ans)

Note sufB has size n+2 but indices up to n used. sufB[k] for k<=min(n,m)<=n fine.

Edge: preB[n] with n=0? n>=1. Fine.

Careful: sufB[n]=preB[n] but suffix max should include preB[n] only for index n; correct.

Time: 2e5, fine.

But note sw might be a running sum for k up to m, but kmax limited by min(n,m). Correct since can't choose more whites than blacks.

Actually also whites not chosen among top-k: could a non-top white be better? No, values fixed sum.

Wait—one subtlety: choosing k whites and top-k whites sum, but maybe it's better to choose a white that's negative together with... no, that's covered by k counting.

Done.
</thinking>

## Approach

For a fixed number `k` of white balls chosen:
- The whites chosen should be the **largest `k`** whites.
- The blacks chosen must number at least `k`, so the best is `max_{j≥k} (sum of top j blacks)` — a suffix maximum of the prefix sums of blacks sorted descending.

Then take the maximum over all `k` from `0` to `min(N, M)` (more whites than blacks is impossible).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    B = list(map(int, data[2:2 + n]))
    W = list(map(int, data[2 + n:2 + n + m]))

    B.sort(reverse=True)
    W.sort(reverse=True)

    # prefix sums of blacks
    preB = [0] * (n + 1)
    for i in range(n):
        preB[i + 1] = preB[i] + B[i]

    # suffix maximum of prefix sums: sufB[k] = max_{j>=k} preB[j]
    sufB = [0] * (n + 2)
    sufB[n] = preB[n]
    for i in range(n - 1, -1, -1):
        a = preB[i]
        b = sufB[i + 1]
        sufB[i] = a if a > b else b

    ans = 0
    sw = 0
    kmax = n if n < m else m
    for k in range(0, kmax + 1):
        if k > 0:
            sw += W[k - 1]
        val = sufB[k] + sw
        if val > ans:
            ans = val

    sys.stdout.write(str(ans) + "\n")

main()
```