Done. **`solution.py`** solves the problem:

**Approach:**
- For each die, build a dict mapping each face value to its multiplicity (count/K gives probability).
- For each pair of dice (i, j), the probability of matching numbers is `Σ_v count_i(v)·count_j(v) / (K_i·K_j)`.
- For each pair, iterate over the die with fewer distinct values and look up counts in the other, so total work is bounded by ~5×10⁶ dict operations for the worst-case input — runs in ~0.26s.

**Verification:**
- Sample 1 → `0.333333333333` (expected `0.333333333333333`) ✓
- Sample 2 → `0.666666666667` (expected `0.666666666666667`) ✓
- Both within the 10⁻⁸ error tolerance; large random stress input (N=100, ΣK=10⁵) completes quickly.