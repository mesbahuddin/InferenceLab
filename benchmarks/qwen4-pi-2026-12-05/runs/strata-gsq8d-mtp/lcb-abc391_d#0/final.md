Done. `solution.py` is complete and verified.

## Solution summary

**Key insight:** columns evolve independently, and the j-th clear removes the j-th-from-bottom block of *every* column simultaneously. So block A (at rank `r` in its column) is gone at time T+0.5 iff `r ≤ minlen` and `T ≥ C[r]`, where `C[r]` is the r-th clear time.

**Deriving clear times** (validated against a step-by-step brute-force simulator):
- Round 1: each column's bottom block free-falls to row 1, arriving at `Y₁ − 1`; so `C[1] = max(Y₁)`.
- Round i: look at the stack height `H` just before clear `i−1`:
  - `H ≥ 2` → the i-th block sits on row 2 and drops into row 1 during the clear step → arrival `C[i−1]`.
  - `H = 1` → it's in free fall and reaches row 1 at `Y_i − 1`.
  - `C[i] = max(arrivals) + 1`.
- `H ≥ 2` ⟺ some block with settle offset `Y_m − m ≤ C[i−1] − i + 1` exists — since `Y_m − m` is nondecreasing, this is a prefix found by binary search.
- If any column is empty, the bottom row never fills → all answers `Yes`.

**Verification:**
- Both samples pass exactly (`Yes Yes No Yes No Yes` / `No No Yes Yes`).
- 12,000+ randomized cases (small and large N, W=1/2/random, empty columns, far-flung Y values) matched the brute-force simulator with zero mismatches.
- Max constraints (N=Q=2×10⁵) run in ~0.5s; complexity O(N log N + Q).