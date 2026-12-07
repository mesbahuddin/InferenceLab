Confirmed: index 0 has target 978 but only 599 total available decrement, so -1 is correct.

Done. **`solution.py`** is complete and verified:

**Approach:**
1. **Key insight:** Each query independently picks any subset of its range to decrement — there's no coupling between indices. So the array can be zeroed with the first `k` queries iff, for *each* index `i`, `nums[i]` is exactly a subset sum of the vals of the queries covering `i`.
2. **Monotonicity:** Feasibility only improves as `k` grows (more vals available), so binary search over `k`.
3. **Feasibility check:** Classic subset-sum with a Python-int bitmask (`bits |= bits << v`), breaking early once the target bit is reachable.

**Complexity:** O(n·q·(max_target/64)) per check × O(log q) binary searches — runs in ~1ms at the maximum constraints.

**Verification:**
- All 4 samples pass ✅
- 300 randomized stress tests against an exhaustive brute-force (enumerating every per-query subset choice) all match ✅
- Timing well within limits at max input sizes ✅