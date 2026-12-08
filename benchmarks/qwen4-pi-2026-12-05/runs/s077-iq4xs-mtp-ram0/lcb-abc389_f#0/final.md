Done — `solution.py` is in the folder and passes all samples.

## Approach

Let `g(x)` = Takahashi's final rating when starting at `x`. Two key facts:

1. **`g` is strictly increasing**: `g(x) = x + h(x)` where `h(x)` = number of matched contests, and `h` is monotone non-decreasing (a contest either bumps both `x` and `x+1` or neither, when their ratings are equal; if ratings differ the gap only grows). Hence `g(x+1) - g(x) ≥ 1` always.
2. Because of monotonicity, the set of starting ratings for which contest `i` fires is a **contiguous interval**: `{x : L_i ≤ g(x) ≤ R_i} = [a_i, c_i - 1]` where `a_i` = first `x` with `g(x) ≥ L_i` and `c_i` = first `x` with `g(x) ≥ R_i + 1`.

So instead of simulating each query separately (`O(NQ)`), I simulate **all possible start ratings at once** with a Fenwick tree over the difference array `d[x] = g(x) − g(x−1)`:

- Prefix sums of `d` are exactly `g`, and all `d` values stay non-negative (`g` strictly increases by ≥1), so a Fenwick **binary-lifting descent** finds "first `x` with prefix ≥ target" in `O(log V)`.
- Per contest: one interleaved descent computing both `a` and `c` (two searches in the same loop), then the range `+1` on `g[a..c-1]` becomes just two point updates `d[a] += 1`, `d[c] -= 1` (the second skipped when `c > V`).
- At the end the whole `g` array is rebuilt with `x + cumsum(deltas)` and queries are answered by direct indexing.

Complexity: `O((N + Q) log V)`, `O(V)` memory.

## Validation

- All 3 samples match (token-for-token; my output ends with a standard trailing newline).
- 900 randomized stress tests vs. a brute-force simulator (varied `V` from 1 to 2000, including degenerate/edge contest shapes) — zero mismatches.
- Edge cases checked (`[1,5e5]`×3, single `[5e5,5e5]`, narrow overlapping contests).
- Worst-case-scale tests (N = 2·10⁵, Q = 3·10⁵, wide ranges so every contest touches the full domain): **≈0.8 s** total, and 60 randomly sampled queries verified against full brute-force simulation on the large input.