Done. `solution.py` is in the folder and matches both samples (the earlier `diff` noise was only a missing trailing newline in the expected files).

## Solution reasoning

**Key structural facts**

1. Blocks never change columns → each column is an independent stack, and within a column blocks keep their relative Y-order forever (a block can only reach row 1 after every block below it is gone).
2. A clearing ("bottom row is full") removes exactly **one block from every column simultaneously**. So if `n_x` is the number of blocks in column `x`, the total number of clearings is `R = min_x n_x` — and if any column is empty at time 0, no clearing ever happens and every block survives forever.
3. Consequently the *r*-th clearing removes the *r*-th smallest-Y block of each column (only for `r ≤ R`).
4. Timing (heights stored 0-indexed, `h = Y-1`):
   - `a_1^(x) = h_1^(x)` — the bottom block free-falls from row `Y` to row 1 in `Y-1` steps.
   - `a_r^(x) = max(c_{r-1}, h_r^(x))` for `r ≥ 2` — the block can't reach row 1 before the one below it is removed at step `c_{r-1}`; otherwise it free-falls in `h_r` steps. (Both effects can coincide, since in a clearing step a block above a removed block shifts down *and* falls again.)
   - `c_r = 1 + max_x a_r^(x)` — the first step after all columns hold a row-1 block.
5. Answer for query `(T, A)`: block `A` with rank `r` in its column is gone from step `c_r` onward → **Yes** iff `r > R` or `T < c_r`.

**Complexity:** `O(N log N + W·R + Q)`, and since `R ≤ N/W`, the clearing loop costs `W·R ≤ N`. Measured at the constraint limits (N = Q = 2·10⁵, several adversarial W/R shapes): ~0.2 s.

**Validation:** a discrete simulator reproducing the rules exactly agreed with the solution on ~2000 randomized cases (small W, varied heights, empty columns, wide time ranges).