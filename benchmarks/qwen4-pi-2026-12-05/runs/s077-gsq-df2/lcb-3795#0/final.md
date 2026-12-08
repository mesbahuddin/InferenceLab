Done. I completed `solution.py` in the working folder.

## Approach

This is a greedy problem. The key observation: after processing the first `k` queries, index `i` can be brought down to 0 if the total value of the available queries covering it is at least `nums[i]` (we choose which indices each query decrements, so we only apply a query where it's needed). So the answer is the **smallest `k`** such that the cumulative coverage `cov[i] >= nums[i]` for every index.

Implementation:
- Maintain a `cov` array; for each query `[l, r, val]`, add `val` to `cov[i]` for `i` in `[l, r]`.
- Track an `unsatisfied` counter (indices where `cov[i] < nums[i]`). Decrement it when a query pushes an index from below `nums[i]` to at least `nums[i]`.
- Return the first `k` where `unsatisfied == 0`; return `-1` if no query achieves it.
- Handle `k = 0` (nums already all zeros) since the problem allows non-negative `k`.

## Verification
- All 4 samples pass.
- Edge cases checked: all-zero nums → `0`, impossible → `-1`, exact single query → `1`.
- Performance: 200 runs at max constraints (n=10, q=1000) take ~0.03s — well within any time limit. The algorithm is O(q·n), trivially fast given the constraints.