The solution is complete and verified. Summary:

**Approach** (in `solution.py`):
- Process contests one at a time, maintaining the composed function `G(x)` = final rating given initial rating `x`. Since `G(x)` is nondecreasing and integer-valued on `[1, M]` (`M` = max of all `R_i` and query values), each contest applies `+1` to the contiguous interval `[a, b]` of `x`'s where `G(x) ∈ [L_i, R_i]`.
- This is implemented with an iterative lazy segment tree (over `[1, M]`) supporting:
  - **find-first** `x` with `G(x) ≥ L` (via `max` descent with lazy push-down) — used to locate both `[a,b]` boundaries,
  - **range add** `+1` on `[a, b]` (push boundary paths, apply to covering nodes, pull `max` back up),
  - **point query** `G(X)` at the end (push along the path, read leaf).

**Verification:**
- All 3 provided samples match expected output.
- 1100+ randomized fuzz trials against brute-force simulation (varied `M`, including powers of two) — all pass.
- Large-scale spot check (300k queries, 2e5 contests) against brute force — all pass.
- Performance: ~2.9s for a 2e5-contest / 3e5-query input (within typical limits).

Edge cases handled: contests whose interval is empty (`G(x) ≥ L` never occurs, or `[a,b]` empty), `M=1` (degenerate single-leaf tree), full-range updates, and all queries answered after all contests.