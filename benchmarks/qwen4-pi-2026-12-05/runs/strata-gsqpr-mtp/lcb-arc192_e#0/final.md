The task is complete. `solution.py` is correct and efficient.

## Summary

**Problem** (from `TASK.md`): Count monotone (+x/+y) paths in a `(W+1)×(H+1)` lattice grid with a rectangular hole `[L,R]×[D,U]` removed, mod 998244353, with `W,H ≤ 10^6`.

**Approach** — band decomposition with closed-form identities (verified numerically with exact `math.comb` before coding, and end-to-end against a brute-force DP):

- Split the grid into **left strip** (cols `0..L-1`), **middle** (cols `L..R`, split by the hole into a **lower band** `[0,D-1]` and **upper band** `[U+1,H]`), and **right strip** (cols `R+1..W`). Paths only cross between bands at column boundaries.
- Core quantity `P(dx,dy) = C(dx+dy+2, dx+1) − 1` (paths from a cell with `dx` columns right, `dy` rows up).
- The answer splits into 7 path classes (static contributions via `RectSum`, plus middle→right, left→middle, and left→middle→right transitions).

**Key breakthrough**: the hard part was the **partial convolution** for the left→middle→right transitions in the *lower* band (partial band `top < H`). Instead of closing it directly, I **swapped the summation order**, turning it into a full convolution with the closed form `Inner(j) = C(a+b+j+3, j+1) − C(a+j+2, a+1)`. The upper band uses a separate verified closed form `Tmid(k) = C(a+wr+n+3, a+wr+2) − C(a+n+2, a+1)`.

**Verification**:
- All 3 samples: `192`, `4519189`, `675935675` ✓
- 1000+ random stress tests vs `brute.py`: 0 mismatches
- Tricky edge cases (`L=0`, `R=W`, `D=0`, `U=H`, thin/full-width holes): 0 mismatches

**Performance**: factorial table sized to `N = W+H+10` (proved safe: all binomial tops ≤ `W+H+3`), binomials inlined to avoid 7M function calls. Worst case runs in **~0.9s**, typical large cases < 0.5s.