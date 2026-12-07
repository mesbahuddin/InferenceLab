Done. **`solution.py`** is complete and verified.

## Summary

**Problem:** Count monotone (right/up) paths in a `(W+1)×(H+1)` grid with a rectangular hole `[L,R]×[D,U]` removed, modulo 998244353. A naive DP is impossible (up to 10¹² cells), so I derived a closed-form solution.

**Key derivation:**
- Let `F(x,y) = C(x+y+2, x+1) − 1` = paths ending at `(x,y)` in the full grid.
- The difference `E = G − F` between the frame DP and full-grid DP satisfies the homogeneous recurrence `E(x,y) = E(x−1,y) + E(x,y−1)` at block cells, with sources `E = −F` at hole cells. Flow from a hole cell dies when it hits another hole cell, so only cells on the hole's **right edge** (`x=R`) and **top edge** (`y=U`) inject surviving flow (escape via the full right column strip / top band):
  - `answer = Σ_blocks F − Σ_{y=D..U} F(R,y)·A_R(y) − Σ_{x=L..R} F(x,U)·A_U(x)`
  - where `A_R(y) = C(W−R+H−y+1, H−y+1) − 1` and `A_U(x) = C(W−x+H−U+1, H−U) − 1`.
- `Σ_blocks F = SumRect(W,H) − Σ_hole F`, where `SumRect(X,Y) = C(X+Y+4, Y+2) − (X+1)(Y+1) − X − Y − 4` and the hole sum uses hockey-stick identities — all O(1).

**Complexity:** O(W+H) time (two edge loops ≤ 10⁶ iterations each + factorial precomputation), O(W+H) memory. Worst-case runtime ≈ 1 second.

**Verification:**
- All 3 samples pass (192, 4519189, 675935675)
- 450+ random small cases cross-checked against a brute-force DP — all match
- Edge cases (empty bands, hole touching borders, single blocks) all correct