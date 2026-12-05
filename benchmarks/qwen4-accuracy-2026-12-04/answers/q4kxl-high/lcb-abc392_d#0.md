<thinking>
For each pair of dice, probability = sum over values of (count_i(v)/K_i) * (count_j(v)/K_j). Maximize over pairs.

N up to 100, so pairs up to 4950. Sum of K up to 1e5. For each die, produce a dict of counts. Then for each pair, iterate over the smaller dict, using the other's counts via get.

Worst case: 4950 pairs, each with dicts of size up to 1e5? Total sum of K is 1e5, so dice sizes sum to 1e5. If we have e.g. 100 dice each of size 1000, pairs = 4950, each iterating min size ~1000 → 4.95e6 operations. Fine.

If one die has 99,001 distinct values... but N>=2 and sum <= 1e5, so e.g. die1 has 50000, die2 has 50000. Pairs among remaining small dice... Actually the max work is sum over pairs of min(size_i, size_j). Worst case with all equal sizes s and n = 1e5/s dice: pairs = C(n,2) * s = n^2 s/2 = (1e5/s)^2 * s /2 = 1e10/(2s). With s small... but n <= 100 so s >= 1000. So 1e10/2000 = 5e6. Fine.

Better: normalize counts to fractions and use dot product.

Let me implement: read input, for each die compute counter dict, store as dict. Then for each pair compute dot product.

Optimization: use arrays. Let's just do straightforward with dict.get.

Also possible speedup: for each pair, iterate over smaller dict.

Print with enough precision.

Code:

import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx=0
    n=int(data[idx]); idx+=1
    dice=[]
    for i in range(n):
        k=int(data[idx]); idx+=1
        vals = data[idx:idx+k]; idx+=k
        c = Counter(vals)
        dice.append(c)
    best = 0.0
    # sort by size to iterate smaller
    for i in range(n):
        for j in range(i+1,n):
            a, b = dice[i], dice[j]
            if len(a) > len(b):
                a, b = b, a
            ia = 1.0/len(a) ... 

Wait, need sum of counts * counts / (K_i*K_j). Actually sum over v of c_a[v]*c_b[v] / (K_i * K_j). So compute s = sum(c_a[v]*c_b.get(v,0) for v in a) then divide by (K_i*K_j). Need K values stored.

Let me store list of (K, dict).

best = max over pairs of s/(K_i*K_j).

Print with format "%.15f" or repr. Use print("%.15f" % best) — precision 1e-8 relative fine. Better print with more digits: print("%.15f").

Let me finalize.

Micro-optimization: precompute dict with count*K? Just do simple.

Also could use intersection via b.keys() & a.keys()... fine.

Let me write:

    best = 0.0
    for i in range(n):
        ki, di = dice[i]
        for j in range(i+1, n):
            kj, dj = dice[j]
            if len(di) > len(dj):
                di, dj, ki, kj = dj, di, kj, ki
            s = 0
            get = dj.get
            for v, c in di.items():
                o = get(v)
                if o:
                    s += c*o
            p = s/(ki*kj)
            if p > best: best = p
    print("%.15f" % best)

Good.
</thinking>

## Analysis

For two dice $i$ and $j$, the probability they show the same number is:

$$P(i,j) = \sum_{v} \frac{c_i(v)}{K_i} \cdot \frac{c_j(v)}{K_j} = \frac{1}{K_iK_j}\sum_v c_i(v)\cdot c_j(v)$$

where $c_i(v)$ is the number of faces of die $i$ showing value $v$.

So: build a count map per die, then for every pair compute the dot product of the count vectors and divide by $K_iK_j$. There are at most $\binom{100}{2}=4950$ pairs.

**Complexity concern:** the work is $\sum_{pairs}\min(\text{distinct}_i,\text{distinct}_j)$. Since $N\le 100$ and $\sum K_i \le 10^5$, the average die size is at least $1000$, so the total work is bounded by roughly $\binom{N}{2}\cdot \frac{\sum K}{N} \approx 4950\cdot 1000 = 5\cdot10^6$ — fast enough. I always iterate over the die with fewer distinct values, and use `dict.get` for fast lookups.

Counting values is done directly on the string tokens (no need to convert to int since values are positive integers without leading zeros).

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        vals = data[idx:idx + k]
        idx += k
        cnt = Counter(vals)
        dice.append((k, cnt))

    best = 0.0
    for i in range(n):
        ki, di = dice[i]
        for j in range(i + 1, n):
            kj, dj = dice[j]
            if len(di) > len(dj):
                di, dj = dj, di
                ki, kj = kj, ki
            get = dj.get
            s = 0
            for v, c in di.items():
                o = get(v)
                if o:
                    s += c * o
            if s:
                p = s / (ki * kj)
                if p > best:
                    best = p

    sys.stdout.write("%.15f\n" % best)

main()
```