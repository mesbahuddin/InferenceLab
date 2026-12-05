<thinking>
The classic result: any operation moves all stones from A into B. The final configuration: the possible XOR values are obtained by partitioning bags into groups; each group has one bag whose total is sum of that group (others 0). XOR of all = XOR over groups of (sum of group). Actually careful: repeated operations — can any partition be achieved? Let's think: with operations, stones accumulate. The standard answer: the set of achievable values equals XOR over subsets partition of the set into blocks, each block's sum XORed. Actually is every partition achievable? Merging A into B: bag A becomes empty, bag B gets sum. Repeating, we can combine groups: to merge two existing groups (each already a bag holding a sum and rest empty), choose bag A holding sum s1, bag B holding sum s2 -> result bag B holds s1+s2. So yes, any partition achievable. Also note N≥2, and there must be at least... hmm, with N=2, if you merge bag 1 into bag 2, then bags are (0, a1+a2). Can't separate. So partitions are all set partitions. But wait — is there a constraint that at least... no constraint.

So the answer is the number of distinct values of XOR of block sums over all set partitions of N elements. N ≤ 12, so Bell(12) = 4,213,597 partitions. That's feasible but we can do DP over subsets: f[S] = set of values? That could blow up. Alternative: DP where we count distinct XOR values — but number of distinct values may be large.

Better: DP over subsets: g[S] = set of achievable XOR values using partition of exactly subset S... but sets can be huge. Actually we can do: dp[mask] = set of values from partitions of mask. Then answer = union over mask of ... hmm no, we need partition of full set, so answer = dp[full mask]. dp[mask] = union over submasks T containing lowest bit of mask of {sum(T)} xor each element of dp[mask\T]. This is exponential in total but might be manageable? The number of distinct values per mask is at most Bell(|mask|) but also at most 2^... Hmm.

Bell(12) = 4213597. The dp over subsets: for mask of size k, dp[mask] size ≤ Bell(k). Total work: sum over masks of submasks * size... For full mask, number of (T, value) pairs = number of partitions containing the lowest bit... roughly Bell(12) = 4.2M. That's fine. But intermediate steps: mask sizes 1..12; total pairs = sum over masks of (number of ways to partition mask) — number of set partitions of a specific set of size k is Bell(k). Sum over masks of Bell(|mask|) = sum_{k=0}^{12} C(12,k) Bell(k) = Bell(13) = 27,644,437. Hmm, Bell(13) = 27644437. That's ~27M operations in Python with sets... might be slow (maybe 30-60 seconds). Let's think of a better approach.

Alternative approach: The known solution for this problem (ABC 296? Actually it's ABC "XOR Partition"?) Let me recall: This is AtCoder ABC 269? Hmm. Let me think: "Find the number of different possible values" with N ≤ 12, A_i ≤ 1e17. I recall a solution: the answer counts distinct XOR of subset-sums over partitions. Hmm, but maybe there's a smarter characterization.

Actually wait. Let's reconsider: XOR of all bags. Note that XOR is linear-ish? Not exactly.

Hmm, let's think: final configuration: each bag has 0 or the sum of a group. The bags not in any group... every bag is in exactly one group. So the value = XOR over groups of sum(group).

Alternative view: consider the multiset of subsets... Hmm.

Let me think about efficiency. Alternative DP: process elements one at a time, maintaining dp[mask] as a set. Use the trick of only iterating over submasks containing lowest set bit. Total pairs ~ Bell(13) ≈ 27.6M. In Python with set operations, this could take maybe 60+ seconds. Too slow probably.

Better idea: use the structure: value = XOR of group sums. Let's think about representing this differently. Hmm.

Alternative: Think recursively: dp[mask] = set of XOR values for partitioning mask. We can compute answer as dp[full]. Use dictionary of sets. Memory: total number of values across all masks could be up to Bell(13) entries — that's 27M set entries which is too much memory in Python (each set with ints... very heavy). Hmm, that's a problem.

Let's think smarter. Note the sample: N=6, answer 84 for 6 elements. Bell(6)=203 partitions, but distinct values 84. So distinct values count is much smaller.

Perhaps the number of distinct values overall is small enough that we can use a different DP: dp over masks where dp[mask] is a set of values, but we prune. Alternatively, we can do a DP where we build partitions incrementally by adding element i to an existing block or a new block, and track only distinct "XOR-so-far plus remaining sums"? Hmm.

Let's think: process elements in order 1..N. State: assignment of processed elements into blocks, but the block sums are determined. The XOR of completed blocks' sums is known, but blocks containing processed elements may still receive more elements later. So state = set partition of processed elements + XOR of sums of "closed" blocks... but we don't know which are closed until the end. Actually at the end, XOR = XOR over all blocks. We could track partial: XOR of all block sums of blocks formed so far (each block contributing its current sum), then when we add element a_j to a block with current sum s, we change contribution: remove s, add s+a_j. So state: (partition of processed elements, XOR of block sums). Then final answer = number of distinct XOR values. The number of states = Bell(k) * distinct XORs — worse.

Hmm, alternative: memoize with dict keyed by (index, tuple of block-representatives?) Hmm.

Let me reconsider complexity. Maybe the standard solution is exactly the submask DP with sets, and N ≤ 12 keeps it fine in C++. For Python we need something efficient.

Idea: Use the fact that only the "grouping" matters, and use a smarter enumeration: For each subset T (the block containing element 0, say), the value = sum(T) xor (partition of rest). We can do iterative: represent dp as a Python set of ints. Let's estimate: for full mask of 12 elements, the number of distinct values ≤ 2^57-ish range, but distinct count could be up to Bell(12)=4.2M.

Total work in the standard DP: for each mask, for each submask T containing lowest bit, we iterate over dp[mask^T] and compute sum(T)^v. Sum over masks of (number of partitions of mask) = Bell(13) ≈ 27.6M element-insertions. Python: set insert of computed int ~ maybe 100ns each? Actually set.add in a loop with XOR and index lookups: maybe 150-300ns each → 27.6M * ~200ns = 5.5s. Plus overhead. Hmm, borderline but maybe acceptable? Risky.

But memory: dp[full] could hold up to 4.2M ints in a set — set of 4.2M ints takes maybe 4.2M * ~60 bytes = 250MB? Python sets: a set with 4M elements has table size 8M slots * 8 bytes pointers = 64MB plus int objects 28 bytes each = 118MB → ~180MB. Plus intermediate dp sets for all masks. That's too much memory potentially.

Hmm, but actual distinct values might be much fewer than Bell numbers. For random A_i up to 1e17, the values are essentially random 57-bit numbers, so distinct count ≈ number of partitions (collisions rare). So dp[full] ≈ 4.2M distinct values. Memory heavy.

Let's think of a smarter approach.

Key insight attempt: Let's think about what values are achievable. Hmm, maybe there's a neat characterization for this problem. Let me search memory: This is AtCoder ABC 291? "XOR Partition"? Hmm, I think it's ABC 259 F? No.

Let me think about the problem from scratch: N ≤ 12, count distinct XOR of block sums over set partitions. Straightforward: DP over set partitions with memo.

Alternative efficient approach: iterate over all partitions using restricted growth strings (canonical), but that's 4.2M partitions for N=12, computing XOR each time — 4.2M operations in Python with recursion; that's maybe 10-20s. Hmm.

Better: DP over masks with sets but organized to reduce work: Standard "set partition DP": dp[mask] = set of XOR values of partitions of mask. Transition: let i = lowest bit of mask; for each submask T of mask containing i: dp[mask] |= {sum[T]} ^ dp[mask ^ T]. Total operations sum over masks: sum_{mask} 2^{|mask|-1} * |dp[mask\T]|... = Bell(13)-ish. Hmm.

Alternative: reduce to "partition into blocks" but we can note that XOR of sums — maybe there's structure allowing counting via linear algebra? Unlikely since sums aren't linear combos with XOR.

Hmm wait. Actually maybe there's a nice characterization. Let's think small: N=2: partitions: {1,2} → a1+a2; {1},{2} → a1^a2. So answer = |{a1+a2, a1^a2}|. Sample 2: a1=a2=1e17: a1+a2 = 2e17, a1^a2 = 0 → 2 values. ✓.

Sample 1: 2,5,7. Partitions: {2,5,7}: 14; {2}{5,7}=2^12=14? Wait 5+7=12, so {2},{5,7} → 2^12 = 14. {5},{2,7} → 5 ^ 9 = 12. {7},{2,5} → 7^7 = 0. {2,5},{7} → 7^7=0. {2},{5},{7} → 2^5^7 = 0. So values: 14, 12, 0 → 3. ✓

OK so brute force over partitions is the intended solution, N ≤ 12.

Now for Python efficiency: Bell(12) = 4,213,597. We need to enumerate partitions and compute XOR of sums. A DP over subsets with sets: dp[full] has up to ~4.2M values.

Alternative approach: DP where dp[mask] is a set, but process differently: Think of it as: choose a subset T for the first block (containing element 0), value contribution sum[T], then recursively partition the rest. So define f(mask) = set of XOR values for partitions of mask. f(0) = {0}. f(mask) = union over T submask of mask containing lowest bit: sum[T] ^ f(mask \ T).

The total number of (mask, T, value) triples = number of ways to choose ordered... = sum over masks of sum over submasks containing lowbit of |f(mask\T)| = sum over masks of (number of partitions of mask) [since each partition of mask corresponds to choosing first block T containing lowbit and a partition of the rest]. So total = sum_{k=0}^{12} C(12,k)*Bell(k) = Bell(13) = 27,644,437.

Memory-wise: we only need f sets; the largest is f(full) ≈ 4.2M ints. But we compute f(full) from unions; we could compute it as a set built incrementally. Memory: 4.2M ints in a set ~ 250MB. Hmm risky. Alternatively use sorted arrays / numpy.

Alternative: Use numpy! Represent f(mask) as a numpy array of distinct values (sorted, unique). Then f(mask) = unique(concat over T of (sum[T] + f(mask\T)) — no, XOR not addition). Numpy supports bitwise XOR elementwise: arr ^ const. So:

f[mask] = np.unique(np.concatenate([sT ^ f[mask ^ T] for T in submasks containing lowbit]))

That works and is fast. Memory: for full mask, concatenating up to 2048 submasks each with up to Bell(11)=678570 elements... total 4.2M elements * 8 bytes = 34MB. Fine. And f sets for all masks: total sum of sizes = sum_k C(12,k) Bell(k) = Bell(13) = 27.6M elements * 8 bytes = 221 MB. Hmm, too much if we keep all. But we can delete masks that are no longer needed. Actually all masks are subsets of the full mask; dp[mask] needed for computing dp[full] requires dp[mask\T] for all masks (since T ranges over submasks containing lowbit, mask\T can be any subset not containing lowbit... let's see: for full mask, T = block containing element 0, and mask\T = any subset of remaining 11 elements). So dp for masks not containing element 0: those 2^11 masks, with sizes up to Bell(11) = 678,570. Sum over subsets of {1..11} of Bell(|S|) = sum_k C(11,k) Bell(k) = Bell(12) = 4,213,597 elements → 34MB. Then dp for masks containing element 0: dp[full] (4.2M) plus others. Total manageable: sum over masks containing element 0 = sum_k C(11,k-1) Bell(k) for k=1..12 = Bell(12) - ... hmm, let's compute: sum_{k} C(11,k-1)*Bell(k). Using identity sum_k C(n,k-1)... = Bell(13)-? Let's just note total over all masks = Bell(13) = 27.6M, and masks not containing 0 contribute Bell(12) = 4.2M, so masks containing 0 contribute ~23.4M elements → 190MB. Hmm, still large but we can process in an order that frees memory: process masks by increasing size; dp[mask] for large masks only depends on smaller ones... Actually dp[mask] depends on dp[mask'] for mask' ⊂ mask, so we go from small to large. At size 12 there's only the full mask. At size 11 there are 12 masks. We can free dp[mask'] once all masks that need it are done. But simpler: note masks of size k depend on smaller. If we process in increasing size, the memory peak is roughly the sum of sizes of two consecutive levels plus... Actually dp[mask] of size ~Bell(k) for each of C(12,k) masks. Level k total elements = C(12,k)*Bell(k). Max over k: k=12: 4.2M; k=11: 12*167861 = 2.0M; k=10: 66*115975 = 7.65M; k=9: 220*77787=17M; k=8: 495*50576=25M; k=7: 792*32299=25.6M; k=6: 924*20349=18.8M. Hmm peaks ~25M elements = 200MB. Too much if we keep all levels.

But we don't need to keep all: dp[mask] is used only by supersets. Better strategy: use recursion / process only what's needed. Actually the cleanest memory-efficient approach: recursion with memo where we compute f(mask) and free children when done. With recursion, dp[full] needs dp of all subsets not containing element 0 (4.2M elements total, 34MB) — fine. Then dp of full needs dp[mask] where mask = complement of T... those are exactly subsets not containing 0. Good. Then dp[mask] (containing 0, size ≥2) needs its own children.

If we do recursion computing f(full), we need f[mask] for masks containing 0 too, but we could free them as soon as computed and no longer needed. Peak memory: at the point of computing f(full), we need all 2^11 masks not containing 0 (34MB) plus the result being built (4.2M*8 = 34MB). But we also need f for other masks containing 0 to compute them... Let's think: recursive function F(mask): if mask == 0 return array([0]); else: i = lowbit; result = concat over submasks T of mask containing i: sum[T] ^ F(mask ^ T). We cache results. Children of F(mask) are subsets of mask not containing i. Memory: The peak occurs near the top. F(full) calls F(complement subsets not containing 0)... Actually F(full) needs F(mask ^ T) for all T containing bit0: those are all subsets of {1..11} — 2048 of them, total 4.2M elements = 34MB (as int64 arrays with duplicates before unique... during unique the intermediate concat is 4.2M elements → fine). Then F(full) has 4.2M. Then recursively, computing each F[mask] for mask ⊆ {1..11} needs smaller ones, but we cache them all: total 4.2M elements. Then when computing F(full), we hold all 2048 cached arrays (34MB) plus building result.

But wait, do we need F for masks containing bit 0? Only F(full) itself needs... no: F(full) uses F of masks not containing bit0. So masks containing bit0 other than full are never needed! Great. So the recursion only needs subsets not containing element 0 plus full. Total memory ~ 34MB (subsets) + 34MB (full) + temporaries. 

But hold on — is that correct? dp[mask] partitions mask; we choose the block containing the lowest element of mask. For full mask, lowest element is 0, so T contains element 0, and mask^T ⊆ {1..11}. Yes. So we never need dp of masks containing element 0 except full. 

So memory is fine: we need dp[S] for all S ⊆ {1,...,11} (2048 sets), computed bottom-up. Total elements (before unique) = sum over S of Bell(|S|) = Bell(12) = 4.2M. Actually with unique applied at each level, sizes shrink to distinct counts. Total stored ≈ up to 4.2M int64 = 34MB. Fine.

Time: computing dp[S] for each S requires concatenating over submasks T of S containing lowbit(S): 2^{|S|-1} submasks, each doing XOR on array of size |dp[S\T]|. Total elements processed = Bell(13) ≈ 27.6M (XOR ops in numpy: fast, ~ maybe 50-100M/s for concatenation... numpy XOR on int64 arrays is fast). Plus np.unique which sorts: total sorting of ~27.6M elements across all → sorting is O(n log n); might be a couple seconds. Should be OK.

Actually we can avoid unique at intermediate levels partially, but unique keeps arrays small which helps. Let's do unique.

Hmm, but there's a subtlety: the number of distinct values might be less than the partition count, so unique helps.

Alternatively, use Python sets with a smarter approach. Let's estimate the numpy approach more concretely:

- Compute sums for all subsets (4096 values).
- dp = dict or list indexed by mask (mask over all 12 elements, but only masks ⊆ {1..11} used, i.e., masks with bit0 = 0, plus full).

Implementation:

```python
import sys
import numpy as np

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    full = (1 << n) - 1
    # sums
    sums = [0] * (1 << n)
    for mask in range(1, 1 << n):
        lb = mask & -mask
        i = lb.bit_length() - 1
        sums[mask] = sums[mask ^ lb] + a[i]
    
    # dp for masks not containing bit 0
    dp = [None] * (1 << n)
    dp[0] = np.zeros(1, dtype=np.int64)
    rest = full ^ 1  # bits 1..n-1
    # iterate over subsets of rest in increasing order of ... we need dp[S] computed after dp[S^T] for all T ⊆ S containing lowbit(S). S^T is a proper subset, so iterate S in increasing numeric order? Not necessarily; S^T < S numerically? T contains lowbit(S), so S^T = S minus lowbit and possibly more. S^T < S since we remove at least the lowbit. Yes, S^T < S numerically. So iterate S ascending.
    for S in range(1, rest+1):
        lb = S & -S
        # submasks T of S containing lb: T = lb | U where U ⊆ S^lb
        others = S ^ lb
        # enumerate U submasks of others: U = (U-1) & others ... standard
        pieces = []
        U = others
        while True:
            T = lb | U
            pieces.append(sums[T] ^ dp[S ^ T])
            if U == 0:
                break
            U = (U - 1) & others
        if len(pieces) == 1:
            dp[S] = pieces[0]
        else:
            cat = np.concatenate(pieces)
            del pieces
            dp[S] = np.unique(cat)
            del cat
    # now full
    others = rest
    pieces = []
    U = others
    while True:
        T = 1 | U
        pieces.append(sums[T] ^ dp[rest ^ U])  # S^T = rest \ U = rest ^ U
        if U == 0:
            break
        U = (U - 1) & others
    res = np.unique(np.concatenate(pieces))
    print(len(res))
```

Wait, for full: T = 1 | U, S = full, S ^ T = rest ^ U. Yes since full ^ (1|U) = rest ^ U (as U ⊆ rest). Good.

Memory concern: for S = rest (all of bits 1..11, i.e., S = 2^n - 2), dp[S] has up to Bell(11) = 678,570 elements; its submasks' dp arrays are all stored: total sum over subsets of {1..11} of sizes = Bell(12) = 4.2M → 34MB. Fine. Then computing full: concatenate 2048 arrays totaling 4.2M elements → 34MB, then unique → sort 4.2M elements. Fine.

Hmm, but wait: for S = rest, pieces total = number of partitions of rest = Bell(11) = 678,570 elements (since each partition corresponds to first block containing lowbit and rest partition). Actually pieces total elements = Bell(11) exactly (counting with multiplicity of distinct values). Right, because sum over T of |dp[S^T]| = number of partitions of S. So total elements across all dp = sum over S ⊆ rest of Bell(|S|) = Bell(12) = 4,213,597. Good, and the full computation concatenates 4.2M elements.

Wait, careful: dp[S^T] sizes are distinct-value counts, which are ≤ Bell(|S^T|), so totals are ≤ those. Fine.

Time: total XOR operations ≈ 4.2M elements for the full step + smaller. Total ~ 4.2M + Bell(12) ... hmm, total across all S: sum over S ⊆ rest of Bell(|S|) = Bell(12) = 4.2M. Plus the full step 4.2M. So ~8.4M element ops total. Very fast with numpy. Plus unique sorting 4.2M → fast.

Wait, I previously computed Bell(13) but that includes dp for masks containing bit 0, which we don't need. Great, so it's even cheaper.

Actually let me double check Bell numbers: Bell(0)=1, B1=1, B2=2, B3=5, B4=15, B5=52, B6=203, B7=877, B8=4140, B9=21147, B10=115975, B11=678570, B12=4213597, B13=27644437. Yes.

Now, without numpy fallback: N ≤ 12; the pure-Python approach with sets would be maybe OK too but let's use numpy with a fallback? The judge presumably has numpy. But to be safe, maybe write pure Python that's efficient enough? Let's think about pure Python with sets: total elements 4.2M for the last level; set operations. Building a set of 4.2M ints: dp[rest] built from 2048 pieces. Union operations: `s = set(); for p in pieces: s |= {sums[T] ^ v for v in dp[...]}` — that's 4.2M XOR+insert operations, maybe 1-2 seconds. Memory: sets of 4.2M ints total across all masks → each int object 28 bytes → 120MB for the full-level set alone... hmm, full mask set 4.2M ints → 4.2M*28 = 118MB plus set table 8M slots*8 = 64MB → 180MB. Might exceed memory limit (typically 1024MB for AtCoder, so fine actually). But risky.

I'll go with numpy, and include a pure-Python fallback in case numpy isn't available.

Actually, let me consider the pure Python fallback carefully but simply: just do the same DP with sets. If numpy import fails, use sets.

Let me also double check the problem's achievability claim more carefully, particularly the claim that any partition is achievable. Operation: choose bags A and B, move all stones from A into B. Note: bags A and B can be any bags (A ≠ B presumably). We want a partition into blocks. Strategy: process blocks one at a time: for each block {i1, i2, ...}, we accumulate. Since stones are all initially separate, we build block sums by repeatedly moving one bag's content into another bag of the same block. To keep separate blocks separate, we never move between blocks. So final: block bags hold their sums, other bags hold 0. Yes, any partition achievable (each block nonempty; note moving requires a target bag in the block, and we can choose which bag ends with the sum). Yes.

Also note: it's possible that a block's bag... yes fine.

So the answer is the number of distinct XOR-of-block-sums over all set partitions. Confirmed with samples.

Edge: N=2 gives 2 distinct typically.

Now, code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = [int(x) for x in data[1:1+n]]
    size = 1 << n
    sums = [0]*size
    for mask in range(1, size):
        lb = mask & (-mask)
        i = lb.bit_length()-1
        sums[mask] = sums[mask ^ lb] + a[i]
    full = size - 1
    rest = full ^ 1
    try:
        import numpy as np
        use_np = True
    except ImportError:
        use_np = False
    if use_np:
        dp = [None]*size
        dp[0] = np.zeros(1, dtype=np.int64)
        for S in range(1, rest+1):
            lb = S & (-S)
            others = S ^ lb
            pieces = []
            U = others
            while True:
                pieces.append(sums[lb | U] ^ dp[S ^ U])
                if U == 0: break
                U = (U-1) & others
            if len(pieces) == 1:
                dp[S] = pieces[0]
            else:
                cat = np.concatenate(pieces)
                pieces.clear()
                dp[S] = np.unique(cat)
                del cat
        pieces = []
        U = rest
        while True:
            pieces.append(sums[1 | U] ^ dp[rest ^ U])
            if U == 0: break
            U = (U-1) & rest
        if len(pieces) == 1:
            res = pieces[0]
        else:
            cat = np.concatenate(pieces)
            pieces.clear()
            res = np.unique(cat)
        print(int(res.size))
    else:
        # set-based fallback
        dp = [None]*size
        dp[0] = {0}
        for S in range(1, rest+1):
            lb = S & (-S)
            others = S ^ lb
            s = set()
            U = others
            while True:
                t = sums[lb|U]
                for v in dp[S ^ U]:
                    s.add(t ^ v)
                if U == 0: break
                U = (U-1) & others
            dp[S] = s
        s = set()
        U = rest
        while True:
            t = sums[1|U]
            for v in dp[rest ^ U]:
                s.add(t ^ v)
            if U == 0: break
            U = (U-1) & rest
        print(len(s))

main()
```

Wait: dp[S ^ U] — S^T where T = lb|U. S ^ (lb|U) = (S^lb) ^ U = others ^ U = S ^ U? Let's check: others ^ U = (S^lb)^U. And S ^ U = S ^ U; since U ⊆ others = S^lb, S ^ U = lb | (others ^ U) which is different from others^U. So I must use others ^ U, i.e., dp[S ^ lb ^ U]. Let me fix: pieces.append(sums[lb|U] ^ dp[others ^ U]).

Similarly for full: S=full, T = 1|U, S^T = full ^ 1 ^ U = rest ^ U. That's correct as written (rest ^ U).

Also note dp[others ^ U] must be already computed: others^U is a proper subset of S (since lb removed), numerically less than S. Yes.

One issue: when n=2, rest = 2 (bit 1). The loop for S in range(1, rest+1): S=1,2. For S=1: lb=1, others=0, U=0: pieces = [sums[1]^dp[0]] = [{a0}]. dp[1] = array([a0]). S=2: lb=2, others=0: pieces=[sums[2]^dp[0]]. dp[2] = {a1}. Then full: U=rest=2: T=1|2=3, dp[rest^U]=dp[0]={0}: pieces=[sums[3]]. Then U==0 break. res = {a0+a1}?? But we also need the partition {a0},{a1} → a0^a1. Hmm! Wait: for full, T = 1|U where U ⊆ rest. U=2 gives T = 3 = full → dp[0] = {0} → value a0+a1. U=0 gives T = 1 → dp[rest ^ 0] = dp[2] = {a1} → value a0 ^ a1. Yes, both included. I mis-stated: pieces has 2 elements. Good.

Also careful with int64 overflow: sums up to 12 * 1e17 = 1.2e18 which is < 9.22e18. XOR of values: all values < 2^60-ish, XOR stays < 2^60. Fine. But sums computed in Python ints, then `sums[T] ^ dp[...]` where dp is numpy int64 array: XOR of a Python int with numpy int64 array. If the Python int is large (1.2e18 fits in int64), numpy will handle: np.int64 array ^ python int → works if it fits in int64. In newer numpy (2.0), the python int is converted per value-based rules; for arrays, python int scalar is treated as weak scalar → result int64. Should be fine. But to be safe, convert: `np.int64(sums[lb|U]) ^ dp[...]`. Since sums ≤ 1.2e18 < 2^63, it fits.

Hmm, one caution: in NumPy 2, `int64_array ^ python_int` where python_int fits in int64 → OK. If it didn't fit, error. It fits.

Another caution: dtype of np.zeros(1) is float64 by default; I set dtype=np.int64 explicitly. Good.

Memory: dp list of size 4096 holding arrays. Total elements ≤ 4.2M → 34MB. Plus the concatenation for full: 4.2M → 34MB, unique creates another copy → 68MB. Fine.

Actually, wait: is the total of dp[S] for S ⊆ rest exactly bounded by Bell(12)? sum over S of (number of distinct partitions) ≤ sum over S of Bell(|S|) = Bell(12) = 4,213,597. Yes.

Time: the full concatenation of 4.2M int64 and unique (sort) → fast.

Let me also consider: could there be an issue where the number of pieces list for full has 2048 entries — fine.

Let's double-check the submask enumeration order and termination. For S: lb = lowbit, others = S ^ lb. U starts at others; loop appends, then if U==0 break else U=(U-1)&others. This enumerates all submasks of others including others itself and 0. Number = 2^{|others|} = 2^{|S|-1}. Correct.

Let me verify with sample 1: n=3, a=[2,5,7]. full=7, rest=6. sums: sums[1]=2, sums[2]=5, sums[3]=7, sums[4]=7, sums[5]=9, sums[6]=12, sums[7]=14.

dp[0]={0}.
S=1: lb=1, others=0: pieces=[sums[1]^dp[0]] = {2}. dp[1]={2}.
S=2: lb=2, others=0: dp[2]={5}.
S=3: lb=1, others=2: U=2: T=3 → sums[3]=7, dp[others^U]=dp[0]={0} → {7}. U=(2-1)&2=0 → append T=1: sums[1]=2 ^ dp[2]={5} → {7}. dp[3]={7,7}→unique {7}. Hmm: partitions of {0,1} (values 2,5): first block containing bit0: {0,1} → 2+5=7; {0},{1} → 2^5=7. Both 7. So dp[3]={7}. Correct.
S=4: lb=4, others=0: dp[4]={7} (a=7).
S=5: lb=1, others=4: U=4: T=5 → sums[5]=9 ^ dp[0]={0} → {9}. U=0: T=1: sums[1]=2 ^ dp[4]={7} → {5}. dp[5]=unique{9,5}={5,9}.
S=6: lb=2, others=4: U=4: T=6: sums[6]=12 ^ dp[0] → {12}; U=0: T=2: 5 ^ dp[4]={7} → {2}. dp[6]={12,2}.
Full: U=6: T=7: sums=14 ^ dp[rest^6=0]={0} → {14}. U=(6-1)&6=4: T=1|4=5: sums[5]=9 ^ dp[6^... rest^U = 6^4=2] = dp[2]={5} → {4}. U=(4-1)&6=0: T=1: sums[1]=2 ^ dp[rest^0=6]={12,2} → {14, 0}. So res = unique{14,4,14,0} = {0,4,14} → 3. ✓ 

Sample 3: trust.

Now let me also write the fallback well. Actually maybe skip fallback and just handle both? I'll include the fallback for safety but keep numpy path primary.

One more consideration: reading input — A_i up to 1e17, fine.

Let me finalize the code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = [int(x) for x in data[1:1+n]]
    size = 1 << n
    sums = [0]*size
    for mask in range(1, size):
        lb = mask & (-mask)
        i = lb.bit_length() - 1
        sums[mask] = sums[mask ^ lb] + a[i]
    full = size - 1
    rest = full ^ 1

    try:
        import numpy as np
    except Exception:
        np = None

    if np is not None:
        dp = [None]*size
        dp[0] = np.zeros(1, dtype=np.int64)
        for S in range(1, rest+1):
            lb = S & (-S)
            others = S ^ lb
            if others == 0:
                dp[S] = np.array([sums[lb]], dtype=np.int64)
                continue
            pieces = []
            U = others
            while True:
                pieces.append(np.int64(sums[lb | U]) ^ dp[others ^ U])
                if U == 0:
                    break
                U = (U-1) & others
            if len(pieces) == 1:
                dp[S] = pieces[0]
            else:
                cat = np.concatenate(pieces)
                dp[S] = np.unique(cat)
                del cat, pieces
        pieces = []
        U = rest
        while True:
            pieces.append(np.int64(sums[1 | U]) ^ dp[rest ^ U])
            if U == 0:
                break
            U = (U-1) & rest
        if len(pieces) == 1:
            res = pieces[0]
        else:
            cat = np.concatenate(pieces)
            res = np.unique(cat)
            del cat
        print(int(res.size))
    else:
        ...
```

Note np.int64(x) ^ array works. Also careful: np.int64(sums[...]) could raise OverflowError if too large — max 1.2e18 < 9.22e18. Fine.

Hmm, one subtle thing: `dp[others ^ U]` when others^U could equal... it's fine.

Also for n up to 12, `size`=4096 arrays allocated in dp list; only those with S ⊆ rest are used, fine.

Fallback pure Python (in case no numpy): use sets as described.

I think that's good. Let me write the final code cleanly.

Also consider a potential edge: the answer counts distinct values including 0. Yes, e.g., all-singletons partition.

Final code.
</thinking>

## Analysis

**Key observation:** An operation "move all stones from bag A into bag B" makes bag A empty. Repeating operations, we can build up any grouping: to form a group, keep repeatedly dumping bags of that group into one bag of that group. So the reachable final configurations correspond exactly to **set partitions** of the N bags, where each block's total sits in one bag and all other bags are 0.

Therefore the answer = number of distinct values of $\bigoplus_{\text{blocks } B} \text{sum}(B)$ over all set partitions of $\{1..N\}$.

**Algorithm:** DP over subsets: `f[S]` = set of XOR values achievable by partitioning subset `S`. Take the lowest bit `i` of `S`, and let `T` be the block containing `i`:
`f[S] = ⋃_{T ⊆ S, i ∈ T} ( sum(T) ⊕ f[S\T] )`.

Only subsets not containing bit 0 (plus the full mask) are ever needed, so total work is about Bell(12)+Bell(12) ≈ 8.4M elements — done efficiently with NumPy vectorized XOR / concatenate / unique (with a pure-Python set fallback).

Verified on sample 1: partitions give {14, 12, 0} → 3.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = [int(x) for x in data[1:1+n]]
    size = 1 << n
    sums = [0]*size
    for mask in range(1, size):
        lb = mask & (-mask)
        i = lb.bit_length() - 1
        sums[mask] = sums[mask ^ lb] + a[i]
    full = size - 1
    rest = full ^ 1

    try:
        import numpy as np
    except Exception:
        np = None

    if np is not None:
        dp = [None]*size
        dp[0] = np.zeros(1, dtype=np.int64)
        for S in range(1, rest + 1):
            lb = S & (-S)
            others = S ^ lb
            if others == 0:
                dp[S] = np.array([sums[lb]], dtype=np.int64)
                continue
            pieces = []
            U = others
            while True:
                pieces.append(np.int64(sums[lb | U]) ^ dp[others ^ U])
                if U == 0:
                    break
                U = (U - 1) & others
            if len(pieces) == 1:
                dp[S] = pieces[0]
            else:
                cat = np.concatenate(pieces)
                pieces = None
                dp[S] = np.unique(cat)
                del cat
            pieces = None
        pieces = []
        U = rest
        while True:
            pieces.append(np.int64(sums[1 | U]) ^ dp[rest ^ U])
            if U == 0:
                break
            U = (U - 1) & rest
        if len(pieces) == 1:
            res = pieces[0]
        else:
            cat = np.concatenate(pieces)
            pieces = None
            res = np.unique(cat)
            del cat
        print(int(res.size))
    else:
        dp = [None]*size
        dp[0] = {0}
        for S in range(1, rest + 1):
            lb = S & (-S)
            others = S ^ lb
            if others == 0:
                dp[S] = {sums[lb]}
                continue
            s = set()
            U = others
            while True:
                t = sums[lb | U]
                for v in dp[others ^ U]:
                    s.add(t ^ v)
                if U == 0:
                    break
                U = (U - 1) & others
            dp[S] = s
        s = set()
        U = rest
        while True:
            t = sums[1 | U]
            for v in dp[rest ^ U]:
                s.add(t ^ v)
            if U == 0:
                break
            U = (U - 1) & rest
        print(len(s))

main()
```