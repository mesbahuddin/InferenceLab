Done. **`solution.py`** is complete and verified.

## Approach

**Key insight:** The current rating as a function of starting rating, `r(x)`, is monotone non-decreasing (provable by induction over contests). So for each contest `[L, R]`, the set of starting ratings that match forms one contiguous interval `[a, b]`:
- `a` = first x with `r(x) ≥ L`, `b` = last x with `r(x) ≤ R` (binary search)
- apply range-add `+1` on `[a, b]`

After processing all N contests, `f(x) = r(x)` is precomputed for all `x ∈ [1, 5·10⁵]`, and each query is an O(1) lookup.

**Implementation** (`solution.py`):
- **Primary (numpy):** block decomposition (block size 512) with per-block lazy adds and a `bend` array of block-end values; interval bounds found via `np.searchsorted` in O(log) per contest. Total O((N + M) · log) — ~1.7 s at max scale (N=2·10⁵, Q=3·10⁵), verified on adversarial patterns (full-range, random, narrow intervals, shifted windows).
- **Fallback (pure Python, if numpy missing):** Fenwick tree over the difference array of match counts, using BIT binary-lifting descent exploiting monotonicity of `x + S(x)` — also ~1 s at max scale, output verified identical.

**Verification:**
- All 3 samples pass ✓
- 300 randomized small cases vs brute-force simulator (numpy path) ✓
- 60 randomized cases through the no-numpy fallback path ✓
- Full-scale outputs (150 random queries per adversarial input) cross-checked against per-query simulation ✓