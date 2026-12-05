<thinking>
For each die, count occurrences of each value. For each pair of dice, compute sum over values of (count_i[v]/K_i)*(count_j[v]/K_j). N up to 100, so pairs 4950, and values up to 1e5. Better: for each die, dictionary of counts. Then for pair, iterate over smaller dict. Total cost: 4950 * min(len(dict_i), len(dict_j)) — worst case each die has many distinct values but sum K <= 1e5. If N=100, then each die could have up to ~1000 distinct values (100*1000=1e5). So pairs 4950 * 1000 = ~5e6, fine.

Actually worst case: dice with 1000 distinct each. Fine.

Let me write:

read input; for each die, Counter. For pairs, compute using the smaller counter.

Use fractions as floats.

Let's code.

import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx=0
    n=int(data[idx]); idx+=1
    dice=[]
    for _ in range(n):
        k=int(data[idx]); idx+=1
        arr = data[idx:idx+k]; idx+=k
        c = Counter(arr)  # strings fine since equal strings means equal numbers
        dice.append(c)
    best=0
    for i in range(n):
        for j in range(i+1,n):
            a=dice[i]; b=dice[j]
            if len(a)>len(b): a,b=b,a
            s=0
            for v,cnt in a.items():
                if v in b:
                    s += cnt*1.0* b[v]
            p = s/(len_a*len_b)
            ...

Wait need K_i lengths, not dict lengths. Store k separately.

p = s/(K_i*K_j). best = max.

Print with enough precision.

Note the counts: probability = sum_v (cnt_a[v]/K_i)*(cnt_b[v]/K_j).

Print best with e.g. "%.10f".

Better: print with high precision: print("%.12f" % best).

Output as float.
</thinking>

## Approach

For each die, count how many faces show each value (a `Counter`). For a pair of dice $i, j$, the probability that they show the same value is:

$$P(i,j) = \sum_{v} \frac{cnt_i(v)}{K_i}\cdot\frac{cnt_j(v)}{K_j}$$

Since $\sum K_i \le 10^5$ and $N \le 100$, each die has at most $\sim1000$ distinct values in the worst case (when N dice share the budget), so iterating over all $\binom{N}{2} \le 4950$ pairs and the smaller distinct-value set is fast enough.

```python
import sys
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    dice = []   # list of (Counter, K)
    for _ in range(n):
        k = int(data[idx]); idx += 1
        arr = data[idx:idx + k]; idx += k
        c = Counter(arr)   # comparing strings is fine: same numeric string <=> same number
        dice.append((c, k))

    best = 0.0
    for i in range(n):
        ci, ki = dice[i]
        for j in range(i + 1, n):
            cj, kj = dice[j]
            a, b = (ci, cj) if len(ci) <= len(cj) else (cj, ci)
            s = 0
            for v, cnt in a.items():
                other = b.get(v)
                if other is not None:
                    s += cnt * other
            p = s / (float(ki) * float(kj))
            if p > best:
                best = p

    print("%.12f" % best)

main()
```