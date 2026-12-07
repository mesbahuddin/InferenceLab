Done. `solution.py` is complete and verified:

- **Samples**: all 4 pass.
- **Correctness**: cross-checked against exhaustive brute force (enumerating every per-query index-subset choice) on 300 random small cases — all match.
- **Performance**: runs in microseconds at maximum constraints (n=10, q=1000).

**Approach** (in `solution.py`):
1. **Key insight**: each query decrements an arbitrary *subset* of its range, and a query can be applied at any indices independently. So a prefix of `k` queries works iff for every index `i`, `nums[i]` is a subset sum of the `val`s of the first `k` queries covering `i`.
2. **Binary search** on `k` (feasibility is monotone — more queries only add subset-sum options).
3. **Feasibility check**: bounded subset-sum per index using a Python-int bitset with binary splitting of value counts (vals ≤ 10, target ≤ 1000), giving ~100 shift operations per index. Returns `-1` if even all queries fail.