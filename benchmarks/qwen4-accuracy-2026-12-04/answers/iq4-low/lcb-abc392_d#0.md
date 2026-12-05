<thinking>
We need max over pairs of sum over common values of cnt_i[v]*cnt_j[v]/(K_i*K_j). Use dict of value -> list of (die index, count). For each value, compute pairs among dice having that value. Complexity: sum over values of (number of dice with that value)^2 could be up to 100^2 * 10^5? No: sum over values of count of dice containing that value; each die contributes at most K_i distinct values... Actually each die contributes number of distinct values ≤ K_i. Sum over values of (d_i)^2 ≤ ... worst case all dice same single value, then 100^2 = 10^4. In general, sum over values of d_v ≤ sum of distinct values per die ≤ 10^5. And d_v ≤ N=100, so sum d_v^2 ≤ 100 * sum d_v ≤ 10^7. That's fine-ish but in Python 10^7 might be slow but acceptable? Let's optimize: only keep top... Alternative approach: for each pair (i,j) compute overlap using smallest die's value set. Sum over pairs min(K_i,K_j) — worst case N=100 all K=1000: 4950 pairs * 1000 = 5M, fine. Actually total sum K ≤ 10^5, so with 100 dice each 1000 faces, min over pairs = 1000, pairs 4950 → 5M operations. Fine. But worst: 100 dice each with 1000 faces but distinct values? Then intersection computed by iterating smaller set and checking membership: 5M dict lookups. That's ok in Python (~ few seconds). Hmm.

Better approach: for each value, keep list of (die, count). Then iterate over pairs of dice lists. Use approach: for each value with dice list L, for each pair in L, add. Sum over pairs could be large as computed 10^7 worst case (100 dice all with same 1000 values → each value has 100 dice → 4950 pairs per value * 1000 values = 4.95M). Fine.

Let's do dict value -> list of (i, cnt). Then for each value, for pairs. Total work = sum over values C(d_v,2) ≤ ~5M worst. Acceptable.

Actually a cleaner bound: total = sum_v C(d_v,2) ≤ (N/2)*sum_v d_v ≤ 50 * 10^5 = 5M. Good.

Implementation:

read input. counts per die via Counter. dice_values: list of dicts value->count.

d = defaultdict(list); for i,dd in enumerate(dice): for v,c in dd.items(): d[v].append((i,c))

best = 0
for v,lst in d.items(): for a in range(len(lst)): for b in range(a+1,len(lst)): ...

But careful: probability = cnt_i*cnt_j/(K_i*K_j). Store per-die K in list.

To speed: precompute per value list, then nested loops using local vars.

Alternatively group by value with counts. Let's write:

ans = 0.0
for lst in d.values():
    if len(lst) < 2: continue
    for i in range(len(lst)):
        vi, ci, ki = lst[i]
        for j in range(i+1, len(lst)):
            vj, cj, kj = lst[j]
            p = ci*cj/(ki*kj)
            if p > ans: ans = p

Hmm tuple unpacking 5M times ~ maybe 5 sec. Alternative: accumulate sums per value using dictionary of pair->score? Better: compute for each die pair? Let's instead do: for each value, get list of counts and K's; then use itertools.combinations.

Alternative faster: For each pair of dice, use the smaller dict to compute overlap counts. Sum over pairs of min distinct counts. Worst case is 4950 * 1000 = 5M too but simpler ops. Hmm.

Alternative smart: sort dice; for each die i, we can use approach where we accumulate over values: for value v with dice list, compute cross products. Use arrays: for value lst of (i,c,k) — could just do:

for v,lst in d.items():
    n=len(lst)
    if n<2: continue
    for x in range(n-1):
        ix,cx,kx = lst[x]
        ikc = 1.0/(kx)
        for y in range(x+1,n):
            iy,cy,ky=lst[y]
            s = cx*cy*ikc/ky
            ...

Still unpacking. Let's just do it; 5M inner iterations in Python is maybe 3-5 seconds. Risky but probably fine given no strict limit stated.

Optimization: we can prune — for each value, only pairs matter; but we could restructure: maintain a matrix score[N][N] and for each value add. Instead, better idea: for each die pair (i,j), the answer is dot product of count vectors / (Ki*Kj). Instead of iterating pairs of dice, we iterate over values with dice lists — same thing.

Alternative optimization: reduce dice: only keep dice that could be optimal? Hmm.

Another trick: For each value, dice list length d. Instead of double loop, we can precompute per-die weight vector. Hmm.

Let me think of a smarter bound: sum over v of C(d_v,2) where d_v ≤ number of dice having value v. Since each die with distinct values contributes at most once per value... Total number of (die, value) incidences I ≤ sum distinct ≤ 10^5 but also I ≤ N * ... whatever. Worst case for sum of squares: 100 dice each with same 1000 values → I=10^5, each value has d=100 → sum C(100,2)*1000 = 4950*1000 = 4.95M.

We can handle this faster using numpy per value? Or restructure: group dice by identical face set? Hmm.

Alternative: For each pair of dice, compute using the smaller die's value set intersecting with larger die's dict, but precompute a "compressed" representation: For die i, map values to indices in a global vocabulary. Then represent each die as a numpy array of counts over vocab (sparse). Then for pairs compute dot via intersecting index arrays: use np.intersect1d or use sorting + np.bincount. With 4950 pairs each with arrays of size 1000, numpy overhead per call ~ 20-50 µs → 4950*5 ops ≈ fine.

Simpler: use Counter and dict of dicts, and compute overlap by iterating over the smaller dict with a dict lookup in the larger. That's pure Python 5M dict lookups → maybe 3s.

Let's do a smarter approach: For each die i, and each value v in die i, we accumulate into a dict keyed by (i,j)? No.

Approach with per-die processing: process dice in order; maintain a "prefix score" matrix? For die i, score(i,j) for j<i requires overlap between die i and j. We can compute using dictionary counting: iterate over die i's values, and for each, add count_i[v]*count_j[v]. If we maintain a structure where for each value we keep a list of (dice so far, count), then for value v with dice list length d, cost d-1. Total cost = sum over v of (number of previous dice having v) = same as sum of pairs = 5M. Same.

But we can vectorize: for each value v, we have counts array c (for dice with that value) and K array. Score contribution for pairs. Instead of Python loop, use numpy: build per value arrays. But building numpy arrays per value costs overhead too (1000 values → fine, only 1000 arrays). Then for each value: c = np.array(list of counts), K = np.array of Ks; compute outer products: matrix = np.outer(c/(K?), ...). Actually contribution = (c_i/K_i)*(c_j/K_j). Let w = c/K. Then outer(w,w) added to score matrix. For d=100: 100x100 outer = 10^4 elements per value, times 1000 values = 10^7 numpy ops but vectorized → fast (10^7 floats = fine, ~ 1000 calls each on 10^4 elements → fast).

But score matrix is 100x100 = 10^4; adding outer products 1000 times → 10^7 element-adds in numpy → fast (~0.05s).

Even simpler: pure numpy approach: create matrix M of shape (N, maxK)? Hmm.

Simplest robust: pure python but with early pruning is fine. Let me just use numpy approach with score matrix accumulation via dictionaries:

For each value v, collect list of (i, count/K_i) → w_i. Then for pairs accumulate. Using numpy: idx = np.array(indices), w = np.array(ws), score[np.ix_(idx,idx)] += np.outer(w,w) — but that adds diagonal and double counts; we just take max over upper triangle at the end, so adding both (i,j) and (j,i) and diagonal is fine as we only look at i<j... but diagonal adds score[i][i] which we ignore. Fine.

Actually simpler: build a full dense matrix using a different method: group dice by identical dict signature? Not needed.

Let me estimate pure python more carefully. Inner loop body: unpacking a tuple and multiplication — maybe 0.3µs each? Python does roughly 30-50M simple ops/sec... A loop with 3-4 operations per iteration: ~ 0.3-0.5 µs. 5M iterations → ~2 seconds. Probably acceptable but let's use numpy for safety, with fallback.

Let me write a solution using dictionaries of counts and then numpy:

import sys, numpy as np
from collections import Counter

def main():
    data = sys.stdin.read().split()
    idx=0; n=int(data[idx]); idx+=1
    dice=[]
    for i in range(n):
        k=int(data[idx]); idx+=1
        vals=data[idx:idx+k]; idx+=k
        c=Counter(vals)
        dice.append(c)
    # value -> list of (die, weight)
    d={}
    for i in range(n):
        k=dice[i].__len__()... need K_i
Actually K_i given. Store Ks.
    score = np.zeros((n,n))
    for v, lst in d.items():
        if len(lst)<2: continue
        idxs=np.fromiter((t[0] for t in lst),dtype=int,count=len(lst))
        ws=np.array([t[1] for t in lst])
        score[np.ix_(idxs,idxs)] += np.outer(ws,ws)

Hmm, np.ix_ with += on duplicate indices doesn't matter since indices unique here.

ans = max over i<j of score. Compute np.max(score + score.T)? Actually since we add both symmetric contributions, score is symmetric. Take max over upper triangle: use np.triu(score,1).max(). Or since diagonal is positive, mask.

ans = np.max(np.where(np.triu(np.ones((n,n),bool),1), score, 0)) — or compute max over i<j manually via loops over n^2=10^4 elements, cheap.

Alternatively skip numpy and just do the pairwise loop but only over pairs, using the smaller die's dict... Let's think about which worst case is realistic in tests. AtCoder ABC (this is ABC 152 E? no... it's ABC 155? Actually it's "Same Dice"? Hmm, it's ABC problem "Choose Two Dice"? Let me recall: ABC 154? Not important). Constraints small; typical intended solution O(sum K_i * N) with counting. N=100, sum K=10^5 → 10^7 in C. Pure Python 10^7 too slow maybe. But with dict-of-values approach worst is 5M.

Let's just use numpy approach — safe. But careful about the fallback if numpy unavailable — it should be available.

Alternatively pure-Python optimization: For each value v, lst entries as tuples (i, w). Use itertools? Let me just do numpy.

Edge: values are strings from input; Counter on strings works fine (equal strings equal numbers). Good.

Let me write:

import sys
from collections import Counter
import numpy as np

def main():
    data=sys.stdin.buffer.read().split()
    p=0
    n=int(data[p]); p+=1
    Ks=[]
    dice=[]
    for i in range(n):
        k=int(data[p]); p+=1
        vals=data[p:p+k]; p+=k
        Ks.append(k)
        dice.append(Counter(vals))
    groups={}
    for i in range(n):
        for v,c in dice[i].items():
            groups.setdefault(v,[]).append((i, c/Ks[i]))
    score=np.zeros((n,n),dtype=np.float64)
    for v,lst in groups.items():
        if len(lst)<2: continue
        idxs=np.array([t[0] for t in lst],dtype=np.intp)
        w=np.array([t[1] for t in lst])
        score[np.ix_(idxs,idxs)] += np.outer(w,w)
    ans=0.0
    for i in range(n):
        for j in range(i+1,n):
            if score[i,j]>ans: ans=score[i,j]
    print("%.12f"%ans)

Wait: careful — for a die with duplicate faces, e.g. "1 1 1 1 1" (K=5), count of 1 = 5, weight = 5/5 = 1. Two dice: die1 (5 faces all 1, w=1) and die3 (K=3, values 1 1 2 → count 1 = 2, w=2/3). Product = 2/3 ≈ 0.6667. Correct matches sample 2.

Sample 1: die1 K=3 w(1)=1/3,w(2)=1/3,w(3)=1/3. die2 K=4: 1:2/4=0.5, 2:2/4=0.5, 3:0. Pair(1,2) at value 1: 1/9? Wait 1/3*0.5 = 1/6. Hmm expected 1/3. Let's recompute: die2 = 4 faces 1 2 2 1 → count(1)=2, count(2)=2 → w(1)=0.5, w(2)=0.5. Die1 w(1)=w(2)=w(3)=1/3. Overlap sum = 1/3*1/2 + 1/3*1/2 = 1/3. Yes = 0.3333. Good, I mis-multiplied: 1/3*1/2=1/6, two of them = 1/3. ✓.

Also handle case where numpy indexing with np.ix_ requires int arrays — fine.

Potential issue: memory for large groups: len(lst) ≤ n = 100, so outer at most 100x100 = 10^4. Number of groups ≤ 10^5. Total 10^9 worst? Hmm: sum over values of len(lst) ≤ sum distinct per die ≤ 10^5. Sum over values of len(lst)^2 ≤ 100 * 10^5 = 10^7. Each value with len(lst)=1 skipped. Groups with len≥2: number could be up to 5*10^4 (each with 2) → 5*10^4 numpy calls, each with overhead ~10-20 µs → 0.5-1s. Plus overhead of creating arrays. Hmm, that's borderline but acceptable.

Alternative: handle small lists (len 2 or 3) with pure Python, larger with numpy. Or do everything in pure Python but with a trick: for lists of length 2, cost is 1 operation.

Let me do: for len(lst) < 8, pure Python double loop; else numpy.

Pure python for len 2: i1,w1 = lst[0]; i2,w2=lst[1]; s=w1*w2; if s>score... but score is numpy — better maintain score as Python list of lists.

Let's maintain score as a list of lists of floats (n x n = 10^4). For pure python inner: score[i1][i2] += w1*w2.

For numpy large groups: could just keep numpy matrix and convert at end. Mixing is annoying. Alternative: pure Python for all, but optimize the inner loop by sorting groups? The worst case for pure Python is 5M iterations ≈ 2-3 s. Combined with hybrid: groups with len ≤ 4 handled in Python (covers the many-small-groups case: total pairs ≤ 6 per group), and len > 4 use numpy (then number of groups ≤ 10^5/5 = 2*10^4, numpy overhead 20µs → 0.4s, plus elements 10^7... hmm 2*10^4 groups each ≥25 elements → 5*10^5 elements only, small). Actually with numpy the element work is bounded by sum of len^2 ≤ 10^7 anyway.

Let's do hybrid with threshold 5:
- Python path for len < 5: pairs count ≤ 6.
- Numpy for len >= 5.

Fine. Let me write it.

Actually simpler and safe: use pure Python for all pairs but note sum of C(d,2) ≤ 5M — with a tight loop. Let me write tight loop:

for lst in groups.values():
    m = len(lst)
    if m < 2: continue
    for a in range(m-1):
        ia, wa = lst[a]
        sa = score[ia]
        for b in range(a+1, m):
            ib, wb = lst[b]
            t = wa*wb
            sa[ib] += t  ... plus tracking max

Hmm, need max tracking: keep global best updated: v = sa[ib] + t; sa[ib] = v; if v>best: best=v. That's ~6 ops per inner iteration. 5M * ~0.15µs*... realistically ~3-4 s. Risky.

Hybrid is better. Let me finalize hybrid.

Code:

import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    Ks = []
    dice = []
    for i in range(n):
        k = int(data[p]); p += 1
        vals = data[p:p+k]; p += k
        Ks.append(k)
        dice.append(Counter(vals))
    groups = {}
    for i in range(n):
        inv = 1.0/Ks[i]
        for v, c in dice[i].items():
            g = groups.get(v)
            if g is None:
                groups[v] = [(i, c*inv)]
            else:
                g.append((i, c*inv))
    score = [[0.0]*n for _ in range(n)]
    best = 0.0
    big = []
    for lst in groups.values():
        m = len(lst)
        if m < 2: continue
        if m < 5:
            for a in range(m-1):
                ia, wa = lst[a]
                sa = score[ia]
                for b in range(a+1, m):
                    ib, wb = lst[b]
                    x = sa[ib] + wa*wb
                    sa[ib] = x
                    if x > best: best = x
        else:
            big.append(lst)
    if big:
        import numpy as np
        S = np.array(score)
        for lst in big:
            idxs = np.array([t[0] for t in lst])
            w = np.array([t[1] for t in lst])
            S[np.ix_(idxs, idxs)] += np.outer(w, w)
        # find max over i<j
        # build mask
        mask = np.triu(np.ones((n,n), dtype=bool), 1)
        Sm = np.where(mask, S, 0.0)
        best = max(best, float(Sm.max()))
    print("%.10f" % best)

Careful: score lists include only i<j entries filled from Python path; numpy path adds symmetric pairs. Then final max computed only over upper triangle. Good.

Note np.ix_ with += : S[np.ix_(idxs,idxs)] += np.outer(...) works since fancy indexing on both sides with unique indices — yes, works correctly with unique index arrays (buffering issue only when indices repeat).

Print formatting: with 1e-8 tolerance, print with 12 decimals.

Edge: if all pairs zero? Impossible since probabilities positive. best ≥ something > 0.

One more consideration: reading input where K_i might exceed given tokens? Assume well-formed.

I think we're good.
</thinking>

## Analysis

For dice $i$ and $j$, the probability of a tie is:

$$P(i,j) = \frac{1}{K_iK_j}\sum_{v} cnt_i(v)\cdot cnt_j(v)$$

where $cnt_i(v)$ is the number of faces of die $i$ showing $v$.

So define a weight $w_i(v) = cnt_i(v)/K_i$. Then $P(i,j) = \sum_v w_i(v)w_j(v)$.

Group values across dice: for each value $v$, collect all dice carrying it together with their weight. For each such group of size $d$, we add contributions for all pairs in the group. Since $\sum_v d_v \le \sum_i (\text{distinct values of }i) \le 10^5$ and $d_v \le N = 100$, the total number of pair-updates is at most about $5\cdot10^6$.

To be fast:
- Small groups (size < 5) are processed in pure Python (at most 6 pairs each).
- Large groups are processed with NumPy via an outer product added into an $N\times N$ score matrix (few groups, so overhead is negligible).

Finally take the maximum over the strict upper triangle.

Verification on sample 1: die1 weights $(1/3,1/3,1/3)$ for values 1,2,3; die2 weights $(1/2,1/2)$ for 1,2 → score $= 1/6+1/6 = 1/3$ ✓. Sample 2: die1 (all 1, K=5) weight 1, die3 (1,1,2, K=3) weight $2/3$ at value 1 → $2/3$ ✓.

```python
import sys
from collections import Counter


def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    Ks = []
    dice = []
    for i in range(n):
        k = int(data[p]); p += 1
        vals = data[p:p + k]; p += k
        Ks.append(k)
        dice.append(Counter(vals))

    groups = {}
    for i in range(n):
        inv = 1.0 / Ks[i]
        for v, c in dice[i].items():
            g = groups.get(v)
            if g is None:
                groups[v] = [(i, c * inv)]
            else:
                g.append((i, c * inv))

    score = [[0.0] * n for _ in range(n)]
    best = 0.0
    big = []

    for lst in groups.values():
        m = len(lst)
        if m < 2:
            continue
        if m < 5:
            for a in range(m - 1):
                ia, wa = lst[a]
                sa = score[ia]
                for b in range(a + 1, m):
                    ib, wb = lst[b]
                    x = sa[ib] + wa * wb
                    sa[ib] = x
                    if x > best:
                        best = x
        else:
            big.append(lst)

    if big:
        import numpy as np
        S = np.array(score, dtype=np.float64)
        for lst in big:
            idxs = np.array([t[0] for t in lst], dtype=np.intp)
            w = np.array([t[1] for t in lst], dtype=np.float64)
            S[np.ix_(idxs, idxs)] += np.outer(w, w)
        mask = np.triu(np.ones((n, n), dtype=bool), 1)
        Sm = np.where(mask, S, 0.0)
        cur = float(Sm.max())
        if cur > best:
            best = cur

    print("%.12f" % best)


main()
```