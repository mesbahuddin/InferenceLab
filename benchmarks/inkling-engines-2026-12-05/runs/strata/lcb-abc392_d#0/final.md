Both sample tests pass. 

**Approach:** For each die, count face frequencies. For each value `x`, every pair of dice containing `x` contributes `(count_i(x)/K_i)·(count_j(x)/K_j)` to that pair's match probability. Accumulating over all values gives each pair's total probability; the answer is the maximum over pairs. Complexity is bounded by `Σ_x d_x²` (d_x = number of dice containing value x), well within limits for N ≤ 100 and total faces ≤ 10⁵.

`solution.py` reads stdin, writes the answer with 15 decimal digits, and matches the expected sample outputs exactly (`0.333333333333333` and `0.666666666666667`).