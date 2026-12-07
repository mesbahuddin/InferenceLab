Done. `solution.py` is complete and verified.

## Approach

**Two-phase solution:**

1. **Window costs** — The minimum operations to make a fixed subarray all-equal is the sum of absolute deviations from its median (make every element the median). I compute this for all `n - x + 1` windows in O(n log x) using a sliding-window median with two heaps (max-heap for the lower half, min-heap for the upper half). Removals from the front are handled with index-stamped lazy deletion — removed entries are marked and only skipped when they surface at a heap top, keeping sums/sizes updated incrementally.

2. **DP for k disjoint windows** — `f[i][j] = min(f[i-1][j], f[i-x][j-1] + costs[i-x])` (skip element `i-1`, or place a window ending at `i`), giving O(n·k) ≈ 1.5M steps for the worst case.

## Verification

- Both samples pass (`8` and `3`).
- 2000 randomized tests against a brute-force combination enumerator all match.
- Performance on n = 10⁵ across window sizes 2 → 33333: ~0.1–0.2s per run, well within limits.

Three bugs were caught during testing: a sign flip when moving entries between heaps, an inverted deviation-sum formula, and stale heap tops exposed by rebalancing (fixed by cleaning after the rebalance step).