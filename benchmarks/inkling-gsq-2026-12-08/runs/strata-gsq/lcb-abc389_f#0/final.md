Done. `solution.py` is written and verified.

## Approach

For each initial rating `x`, the final rating is `f(x) = x + c(x)`, where `c(x)` = number of contests where the rating lands in `[L_i, R_i]` (it increases by exactly 1 per such contest). `f` is **strictly increasing**, so for each contest the set of `x` that qualify is a contiguous range `[a, d)`:

- `a` = smallest `x` with `f(x) ≥ L_i`
- `d` = smallest `x` with `f(x) ≥ R_i + 1`

We maintain `c(x)` with a **Fenwick tree** (range add via point updates at `a` and `d`), and find `a`/`d` by binary search over `x` using a prefix-sum query (`f(x) = x + c(x)`).

- Contests: O(log MAX · log MAX) each (binary search + BIT)
- Queries: O(log MAX) each

Complexity: `O((N + Q) log²(MAXV))`, using a 5×10⁵-sized BIT. Max-size random benchmark (2×10⁵ contests, 3×10⁵ queries) runs in ~4.2s.

## Verification
- All three samples in `samples/` match expected output.
- Brute-force comparison on random inputs (30 small random trials + 20 larger trials) all match.