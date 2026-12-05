<thinking>
We need to compute for each pair of dice, sum over values v of cnt_i[v]/K_i * cnt_j[v]/K_j, maximize.

N up to 100, so pairs = 4950. Total sum of K up to 1e5. We need efficient intersection counting. Use counts per die as dictionary. For each pair, iterate over smaller dict. Worst case: two dice each with 5*10^4 distinct... but sum K ≤ 1e5. Pairwise sum over min(|dict_i|,|dict_j|): worst case with 100 dice each of 1000 faces → pairs 4950 * 1000 = ~5e6, fine. With 2 dice of 5e4 each: 5e4. With 2 dice of 5e4 and 5e4... sum limit 1e5 so e.g. two dice 50000 each: 50000 work. Generally sum over pairs of min sizes ≤ ... For dice with sizes k_i, sum_{i<j} min(k_i,k_j) ≤ sum_i k_i * something... Actually worst case all equal size s, n dice: pairs = n(n-1)/2 * s, with n*s = 1e5 → = (1e5/s)/2 * (1e5/s -1) * s ≈ 1e5*1e5/2/s = 5e9/s with n = 1e5/s ≤ 100 → s ≥ 1000 → 5e6. Fine.

Better approach: use global count arrays and bit tricks? Simpler: dictionaries.

Let me write:

import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx=0
    n=int(data[idx]); idx+=1
    dice=[]
    for _ in range(n):
        k=int(data[idx]); idx+=1
        vals = data[idx:idx+k]; idx+=k
        c = Counter(vals)  # strings fine? better ints
        dice.append(c)
    best = 0
    for i in range(n):
        for j in range(i+1,n):
            a,b = dice[i],dice[j]
            if len(b)>len(a): a,b=b,a
            s=0
            for v,c in a.items():
                if v in b:
                    s += c*b[v]
            p = s/( (sum a.values()) * (sum b.values()) )  # = K_i*K_j
            if p>best: best=p
    print(best)

Use ints for keys. Convert with map(int,...).

Print with enough precision: print("%.10f" % best) — but for values like 0.666..., that's fine. Print with repr? Use print("%.12f" % best).

Careful: precision requirement 1e-8 relative. Printing %.10f is fine.

Let's write final code.
</thinking>

## Analysis

For two dice $i$ and $j$, the probability of a match is:

$$P(i,j) = \sum_{v} \frac{cnt_i(v)}{K_i} \cdot \frac{cnt_j(v)}{K_j} = \frac{1}{K_i K_j}\sum_v cnt_i(v)\cdot cnt_j(v)$$

So we need to maximize this over all pairs. With $N \le 100$, there are at most 4950 pairs. For each pair, iterate over the smaller dictionary of face counts and look up in the larger one. Since $\sum K_i \le 10^5$, the total work stays small (worst case around a few million operations).

Steps:
1. Read each die, build a `Counter` of face → multiplicity.
2. For each pair, compute $\sum_v cnt_i(v)cnt_j(v)$ by iterating the smaller counter.
3. Divide by $K_i \cdot K_j$, track the maximum.
4. Print with high precision.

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
        vals = list(map(int, data[idx:idx+k]))
        idx += k
        c = Counter(vals)
        dice.append((k, c))

    best = 0.0
    for i in range(n):
        ki, ci = dice[i]
        for j in range(i+1, n):
            kj, cj = dice[j]
            if len(cj) < len(ci):
                a, b = cj, ci
            else:
                a, b = ci, cj
            s = 0
            bget = b.get
            for v, c in a.items():
                o = bget(v)
                if o is not None:
                    s += c * o
            p = s / (ki * kj)
            if p > best:
                best = p

    sys.stdout.write("%.12f\n" % best)

main()
```