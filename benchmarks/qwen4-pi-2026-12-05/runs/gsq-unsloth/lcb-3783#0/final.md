Done. `solution.py` is complete and verified:

**Approach** — greedy digit-by-digit construction with counting:
- With `o` odd and `e` even values remaining, once the next required parity is fixed, the parity pattern for the rest is forced (strictly alternating). The number of completions is `P(o,a) · P(e,b)` (falling factorials), where `a,b` are the forced counts of odd/even slots.
- Counts are capped at `2·10^15` (> max `k = 10^15`), keeping arithmetic fast; capped values are always ≥ k so branch decisions stay exact.
- For odd `n` the first element must be odd (one more odd value than even); for even `n` both parities are allowed.

**Verification:**
- All 3 samples pass.
- Exhaustive brute-force match for n ≤ 9, including k exactly at/just past the permutation count.
- Cross-checked against an exact big-int reference for n up to 14 with k up to 10^15.
- n=100, k=10^15 runs in ~0.5 ms with a valid alternating output.