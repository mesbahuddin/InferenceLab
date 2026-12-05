<thinking>
We need to compute for each pair of dice, sum over values of count_i(v)*count_j(v)/(K_i*K_j), and take max.

N ≤ 100, so pairs ≤ 4950. Sum of K ≤ 1e5. For each die, represent counts as dict. Then for each pair, iterate over the smaller dict. Worst case: two dice each with 50000 distinct faces — then dict intersection over 50000 elements × 4950 pairs = too much? Let's think: total sum of K is 1e5. If we have pairs, the cost per pair is min(|dict_i|, |dict_j|). Sum over all pairs of min sizes... With N=100 dice and total 1e5 faces, average 1000 faces per die. Then pairs cost ~1000 each × 4950 = ~5e6, fine. Worst case: to maximize sum over pairs of min(k_i,k_j) subject to sum k_i = 1e5. min is bounded... if all dice equal size k, sum = C(100,2)*k = 4950k with 100k=1e5 → k=1000 → 4.95e6 operations. That's acceptable in Python (a few seconds maybe). Could optimize with Counter intersection but let's do reasonably efficient: use dict, iterate over smaller.

Actually we could speed up: sort dice by size, then for each pair iterate over the smaller one and look up in the bigger. That's what I'd do.

Alternative optimization: use the fact that answer = max over pairs. Use arrays with a value->index mapping and bitset? Probably not needed.

Let me write:

Read all input via sys.stdin.buffer.read().split().

Then parse.

For each die, build a dict count.

Then compute.

Micro-optimization: sort by len ascending. For pair (i,j) with i<j... we want min size. Let's sort so that sizes ascending: sizes[0]<=sizes[1]<=... For pair i<j, min = sizes[i] if we iterate over i and look up in j. So loop over j from 1..n-1, loop i from 0..j-1, compute sum over d in dice[i] of d.get(v,0) — wait we need count_i(v)*count_j(v). Iterate over the smaller die i (which has fewer entries), and look up in bigger.

Better: precompute for each die a dict. Then for pair (i,j): s = sum(c_i[v]*c_j[v] for v in c_i) — iterating over smaller dict i.

We can speed up further: convert dicts to use only keys, and use dict intersection? Alternatively, use arrays: map global values to indices; then for each pair, we need dot product of two sparse vectors. Could use numpy: represent each die as a numpy array over global value space? Size up to 1e5+1, with 100 dice → 100*1e5 = 1e7 floats = 80MB, too big maybe. Use sparse: for each die, arrays of indices and counts. For pair, use sorting/merge. Hmm.

Alternative faster approach: use numpy with a global index. For each die, counts array of length M (M ≤ 1e5) as int32? 100*1e5*4 bytes = 40MB. Might be fine but risky. Better approach: for each pair, compute using numpy arrays of nonzero indices only.

Simplest: dict-based with the pure Python loop ~5e6 iterations worst case. That should run in ~2-3 seconds. Let's try to optimize a bit.

Trick: instead of dict lookups with multiplication, use:
s = sum(cj[v] for v in ci if v in cj) — but need product. Since each die's value appears possibly multiple times, product matters.

Alternative: For each die, build dict value->count. Then for pair, iterate over the smaller dict items: total += cnt * big.get(v, 0).

Let me consider numpy approach for safety:

Global mapping: values to 0..M-1 where M = number of distinct values across all dice. Build arrays: for each die, sorted unique indices and counts.

For pair computation, we can do: for die i (smaller), indices array X_i and counts C_i. For die j, build a sparse dict... Hmm.

Actually another approach: merge all: total sum over pairs. Let's do: for each die, store dict. Then compute pair sums with Python loops but use the "common keys" precomputation.

Let's estimate worst-case more carefully: sum of min over all pairs. Given sum k_i ≤ 1e5 with N=100. To maximize sum_{i<j} min(k_i,k_j): all equal k=1000 gives 4950*1000 = 4.95e6. Alternatively make some dice tiny and others huge — min with tiny is tiny. So max ~5e6. Actually if one die has 1e5 and rest have 0... but K_i ≥ 1, so 99 dice have at least 1 face. So max is around 5e6 dict operations. Python: ~5e6 iterations of sum with dict.get → maybe 2-4 seconds. Hmm, borderline but likely OK.

Let's optimize with numpy per-pair using arrays:

Approach: global value index. For each die, create numpy array of size M with counts? 100 arrays of 1e5 int32 = 40MB. Then for each pair compute np.dot — 4950 * dot of length 1e5 = 4.95e8 flops but numpy dot is fast (~ maybe 0.1s per 1e8 with BLAS? actually int32 dot uses BLAS? np.dot for int32 uses its own loop, still ~1e9/s). 4950 dots × 1e5 = 4.95e8 element operations. That's maybe 0.5-1s. But memory 40MB fine. But M could be 1e5 distinct values while dice total only 1e5 faces... M ≤ 1e5 anyway. Hmm, but if all dice have 1000 faces, M ≤ 1e5 too. Then arrays are 1e5 length but mostly zeros → wasteful.

Better sparse approach: for each pair, take the smaller die's index array and use np.searchsorted into the larger die's sorted index array, then compare. That is: for die i sorted indices X (size k_i), for die j sorted indices Y with counts C: pos = np.searchsorted(Y, X); found = (pos < len(Y)) & (Y[np.minimum(pos, len(Y)-1)] == X); contributions = C_i[found] * C[pos[found]].sum. Cost per pair ~ k_i * log k_j vectorized → fast. 4950 pairs × numpy overhead (~10 numpy calls each with small arrays) → 4950 * maybe 50µs = 0.25s. Good.

But complexity of code. Let's consider simpler: pure Python with dict, but optimize inner loop:

For pair (i,j): use intersection via dict_items & dict_items? `ci.items() & cj.items()` uses hashing of tuples — actually dict view intersection uses hash of items, works but might be slower.

Alternatively use: `sum(map(cj.get, ci, repeat... ))` hmm.

Trick: precompute for each die the dict. Then:

total = 0
for v, c in ci.items():
    total += c * cj.get(v, 0)

Alternatively use sum with generator: s = sum(c*cj[v] for v,c in ci.items() if v in cj) - double lookup.

Another trick: since counts multiply, we could precompute per-die arrays and use numpy on the sparse indices with searchsorted. I'll go with numpy searchsorted approach for robustness, but fall back if numpy unavailable? numpy is usually available.

Actually, let's think of a cleaner numpy approach: Since M ≤ 1e5 and N ≤ 100, build a matrix of shape (N, M) int32? Memory = 100 * 1e5 * 4 = 40MB. Then compute G = Mat @ Mat.T (100x100) via BLAS with float64 — but float64 would be 80MB. int32 matmul: numpy uses its own loop for integer matmul, 100*100*1e5 = 1e9 ops → too slow.

Alternative: use float32: Mat as float32 (100 x 1e5) = 40MB, then Mat @ Mat.T using BLAS sgemm: 1e9 flops... sgemm on modern CPU maybe 10-50 GFLOPS → 0.02-0.1 s. That's fine. But memory 40MB + BLAS output. Actually with sparse dice, dense matrix wasteful but ok. Hmm, but M could be up to 1e5 and if dice are big... Let's cap: M ≤ min(1e5, sum K) ≤ 1e5. So matrix is at most 100 x 1e5 float32 = 40 MB. That's acceptable typically (memory limit maybe 256MB).

But actually sparse searchsorted approach is more memory-friendly and fast. Let me write it.

Plan:
1. Read input.
2. Build global value→index map.
3. For each die: collect indices with counts (using dict of index→count, then sorted arrays idx, cnt as numpy int64 arrays, sorted by idx).
4. For each pair i<j: let s be the one with smaller len(idx). pos = searchsorted(Y.idx, X.idx); clip; match = Y.idx[clip] == X.idx; sum = dot(X.cnt[match], Y.cnt[clip[match]]); p = sum / (K_i * K_j). Track max.

Number of pairs 4950, each with ~8 numpy ops → fine.

Actually simpler: since N is small, we can just do pure Python but with a smarter approach: For each die, dict. For pairs, iterate over smaller dict. Worst 5e6 iterations. Let me just use numpy to be safe but also handle case where numpy import fails (fallback to dict). Eh, I'll just use numpy.

Hmm, wait — maybe even simpler: pure Python approach using dict but only over the union of common values. Let's just do numpy.

Let me code:

```python
import sys
import numpy as np

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    idxmap = {}
    dice = []
    for i in range(n):
        k = int(data[pos]); pos += 1
        vals = data[pos:pos+k]; pos += k
        counts = {}
        for v in vals:
            iv = idxmap.get(v)
            if iv is None:
                iv = len(idxmap)
                idxmap[v] = iv
            counts[iv] = counts.get(iv, 0) + 1
        items = sorted(counts.items())
        idx = np.fromiter((x[0] for x in items), dtype=np.int64, count=len(items))
        cnt = np.fromiter((x[1] for x in items), dtype=np.int64, count=len(items))
        dice.append((idx, cnt))
    best = 0.0
    # sort by size ascending
    order = sorted(range(n), key=lambda i: len(dice[i][0]))
    for a in range(n):
        i = order[a]
        xi, ci = dice[i]
        ki = len(xi)
        for b in range(a+1, n):
            j = order[b]
            xj, cj = dice[j]
            # iterate over smaller: i has <= j size since sorted ascending
            p = np.searchsorted(xj, xi)
            np.clip(p, 0, len(xj)-1, out=p)  # careful if len(xj)==0, but K>=1 so len>=1
            m = xj[p] == xi
            s = int(np.dot(ci[m], cj[p[m]]))
            prob = s / (k_i * k_j)
```

Wait, need K_i, K_j which are the face counts (with duplicates). Store separately.

Note: since sizes sorted ascending, len(xi) ≤ len(xj), so searchsorted into xj of xi's values gives the smaller work. Good.

Careful with clip when len(xj)==0 — can't happen since K_i≥1.

Also p dtype: searchsorted returns intp. np.clip with out=p fine.

Let me also handle: `ci[m]` where m boolean — fine.

Optimization: we could compute using take. Fine.

Alternatively simpler: precompute a big lookup? Since M ≤ 1e5 and N ≤ 100, we could for each die i compute a numpy dense array over M and dot... no, sparse is fine.

Alternative micro-opt: Instead of searchsorted per pair, note that for the pair we can precompute a mapping from die i's global index to die j's local position... same thing.

Let me also double check answer: probability = sum_v c_i(v) c_j(v) / (K_i K_j). Yes.

Test sample 1: die1 counts {1:1,2:1,3:1}, die2 {1:1,2:2}, die3 {1..6:1}. pair(1,2): 1*1 + 1*2 = 3, /(3*4)=0.25? Hmm expected 1/3.

Wait sample: die 2 faces are 1 2 2 1 → counts {1:2, 2:2}. pair(1,2): value1: 1*2=2, value2: 1*2=2 → total 4, /12 = 1/3. Yes correct.

Output format: print with enough digits, e.g., print("%.10f" % best) or repr. Sample output "0.333333333333333". Use print(best) which gives repr with 17 sig digits, fine. Or format with 12 decimals. I'll use print("%.10f" % best)? Absolute/relative error 1e-8 — "%.10f" gives 1e-10 absolute precision, fine for values ≤1. Actually better: print("%.12f").

Let's write final code with a fallback if numpy isn't available — I'll just include a pure-Python fallback using dicts.

Actually let me reconsider: maybe pure Python is fine and simpler. Let's estimate more carefully: inner loop `sum(c * cj.get(v, 0) for v, c in ci.items())`. 5e6 iterations with generator overhead ~ maybe 0.6µs each → 3 seconds. Risky. Numpy is safer. But if numpy unavailable, fallback.

I'll write both, with try/except import.

Code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    dice = []
    for _ in range(n):
        k = int(data[p]); p += 1
        vals = data[p:p+k]; p += k
        d = {}
        for v in vals:
            d[v] = d.get(v, 0) + 1
        dice.append((k, d))
    order = sorted(range(n), key=lambda i: len(dice[i][1]))
    best = 0.0
    try:
        import numpy as np
        # build global mapping
        ...
    except ImportError:
        for a in range(n):
            i = order[a]
            ki, di = dice[i]
            for b in range(a+1, n):
                j = order[b]
                kj, dj = dice[j]
                if len(di) > len(dj):
                    s = di; t = dj
                else:
                    s = dj; t = di
                tot = 0
                get = t.get
                for v, c in s.items():
                    tot += c * get(v, 0)
                prob = tot / (ki * kj)
                if prob > best: best = prob
    print("%.12f" % best)
```

For numpy version, do the global index mapping.

Let me write the numpy version carefully.

```python
import numpy as np
valmap = {}
arrays = []
for k, d in dice:
    idxs = []
    cnts = []
    for v, c in d.items():
        gi = valmap.get(v)
        if gi is None:
            gi = len(valmap)
            valmap[v] = gi
        idxs.append(gi); cnts.append(c)
    pair = sorted(zip(idxs, cnts))
    idx = np.array([x[0] for x in pair], dtype=np.int64)
    cnt = np.array([x[1] for x in pair], dtype=np.int64)
    arrays.append((idx, cnt))
sizes = sorted(range(n), key=lambda i: len(arrays[i][0]))
best = 0.0
for a in range(n):
    i = sizes[a]
    xi, ci = arrays[i]
    ki = dice[i][0]
    for b in range(a+1, n):
        j = sizes[b]
        xj, cj = arrays[j]
        kj = dice[j][0]
        q = np.searchsorted(xj, xi)
        np.minimum(q, len(xj)-1, out=q)
        m = xj[q] == xi
        if m.any():
            s = int(np.dot(ci[m], cj[q[m]]))
            if s:
                prob = s / (ki*kj)
                if prob > best: best = prob
```

Note q dtype intp; np.minimum with int works.

That's fine. Note total distinct values M could be up to 1e5 — searchsorted fine.

Simplification: Actually the numpy overhead per pair might dominate for small dice (e.g., dice with 1 face → searchsorted on 1 element). 4950 pairs * ~10 numpy ops * ~1µs = 50ms. Fine.

Alternatively hybrid: if min size small (< 30), use pure Python. Let's do that for speed.

Actually simpler: just choose pure Python when min(len) is small. Let me include:

```python
        if len(xi) <= 20:
            # pure python with dicts... but we don't have dicts in numpy branch
```
Hmm, we do have dice dicts. Let's keep dicts too. Use: if min size <= 16: use dict path. Otherwise numpy.

I'll write it cleanly: keep both representations.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    dice = []
    for _ in range(n):
        k = int(data[p]); p += 1
        vals = data[p:p+k]; p += k
        d = {}
        for v in vals:
            if v in d:
                d[v] += 1
            else:
                d[v] = 1
        dice.append((k, d))
    order = sorted(range(n), key=lambda i: len(dice[i][1]))

    try:
        import numpy as np
    except Exception:
        np = None

    if np is not None:
        valmap = {}
        arrays = []
        for k, d in dice:
            items = []
            for v, c in d.items():
                gi = valmap.get(v)
                if gi is None:
                    gi = len(valmap)
                    valmap[v] = gi
                items.append((gi, c))
            items.sort()
            idx = np.fromiter((t[0] for t in items), dtype=np.int64, count=len(items))
            cnt = np.fromiter((t[1] for t in items), dtype=np.int64, count=len(items))
            arrays.append((idx, cnt))

    best = 0.0
    for a in range(n):
        i = order[a]
        ki, di = dice[i]
        for b in range(a+1, n):
            j = order[b]
            kj, dj = dice[j]
            minlen = len(di) if len(di) < len(dj) else len(dj)
            if np is not None and minlen > 24:
                xi, ci = arrays[i]
                xj, cj = arrays[j]
                if len(xi) > len(xj):
                    xi, ci, xj, cj = xj, cj, xi, ci
                q = np.searchsorted(xj, xi)
                np.minimum(q, len(xj)-1, out=q)
                m = xj[q] == xi
                s = int(np.dot(ci[m], cj[q[m]])) if m.any() else 0
            else:
                if len(di) > len(dj):
                    s = di; t = dj
                else:
                    s = dj; t = di
                tot = 0
                get = t.get
                for v, c in s.items():
                    x = get(v)
                    if x:
                        tot += c * x
                s = tot
            prob = s / (ki * kj)
            if prob > best:
                best = prob
    print("%.12f" % best)

main()
```

Wait: in the numpy branch, arrays[i] sorted by global index. The condition minlen > 24 with sizes sorted ascending: len(di) ≤ len(dj), so minlen = len(di). Fine.

One concern: searchsorted on int64 arrays with the same type - fine.

Edge: q could be all zeros → np.minimum(q, len-1) fine, m checks equality.

Double check sample 2: die1: 1:5 (k=5), die2: 2:4, die3: 1:2,2:1 (k=3). pair(1,3): value1: 5*2=10 → /(5*3)=10/15=0.6667. Correct.

Print format: "%.12f" for 0.666666666667 → "0.666666666667". Error within 1e-8? 0.666666666667 vs true 0.666... difference ~3e-13. Fine.

Done.
</thinking>

## Analysis

For each pair of dice $(i, j)$, the probability of getting the same number is:

$$P(i,j) = \frac{\sum_v \text{cnt}_i(v)\cdot \text{cnt}_j(v)}{K_i \cdot K_j}$$

where $\text{cnt}_i(v)$ is the number of faces of die $i$ showing $v$.

Since $N \le 100$, there are at most 4950 pairs. The cost of each pair is $O(\min(K_i,K_j))$ if we iterate over the smaller die's dictionary. The worst case (all dice ~1000 distinct faces) gives ~5·10⁶ operations, which is workable but slow in pure Python, so I use a vectorized NumPy approach for large overlaps:

- Map every value globally to an index.
- Store each die as sorted (index, count) arrays.
- For a pair, `np.searchsorted` the smaller die's indices into the larger one, keep matches, and take a dot product.

Small overlaps fall back to plain dictionary loops (less NumPy overhead).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    dice = []
    for _ in range(n):
        k = int(data[p]); p += 1
        vals = data[p:p+k]; p += k
        d = {}
        for v in vals:
            if v in d:
                d[v] += 1
            else:
                d[v] = 1
        dice.append((k, d))

    order = sorted(range(n), key=lambda i: len(dice[i][1]))

    try:
        import numpy as np
    except Exception:
        np = None

    arrays = None
    if np is not None:
        valmap = {}
        arrays = []
        for k, d in dice:
            items = []
            for v, c in d.items():
                gi = valmap.get(v)
                if gi is None:
                    gi = len(valmap)
                    valmap[v] = gi
                items.append((gi, c))
            items.sort()
            idx = np.fromiter((t[0] for t in items), dtype=np.int64, count=len(items))
            cnt = np.fromiter((t[1] for t in items), dtype=np.int64, count=len(items))
            arrays.append((idx, cnt))

    best = 0.0
    for a in range(n):
        i = order[a]
        ki, di = dice[i]
        li = len(di)
        for b in range(a + 1, n):
            j = order[b]
            kj, dj = dice[j]
            lj = len(dj)
            minlen = li if li < lj else lj
            if arrays is not None and minlen > 24:
                xi, ci = arrays[i]
                xj, cj = arrays[j]
                if len(xi) > len(xj):
                    xi, ci, xj, cj = xj, cj, xi, ci
                q = np.searchsorted(xj, xi)
                np.minimum(q, len(xj) - 1, out=q)
                m = xj[q] == xi
                if m.any():
                    s = int(np.dot(ci[m], cj[q[m]]))
                else:
                    s = 0
            else:
                if li > lj:
                    s = di; t = dj
                else:
                    s = dj; t = di
                tot = 0
                get = t.get
                for v, c in s.items():
                    x = get(v)
                    if x:
                        tot += c * x
                s = tot
            prob = s / (ki * kj)
            if prob > best:
                best = prob

    sys.stdout.write("%.12f\n" % best)

main()
```