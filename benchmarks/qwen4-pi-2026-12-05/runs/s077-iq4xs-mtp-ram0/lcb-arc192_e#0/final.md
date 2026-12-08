Done. `solution.py` is complete and verified.

## Approach

The town is the rectangle `[0..W]×[0..H]` with the hole `[L..R]×[D..U]` removed. A brute-force DP is O(W·H) = 10¹² — impossible — so I derived a closed-form/counting solution:

**Useful building blocks**
- `g(x,y) = C(x+y+2, x+1) − 1` — monotone paths ending at `(x,y)` in a full rectangle (start anywhere).
- `N(w,h) = C(w+h+2, w+1) − 1` — monotone paths starting anywhere and ending anywhere in a `(w+1)×(h+1)` box.
- Total paths of the whole rectangle: `T(W,H) = C(W+H+4, W+2) − (W+H+4) − (W+1)(H+1)` (double hockey-stick).

**Key idea:** every full-rectangle path that isn't valid *touches the hole*. Classify invalid paths by their **first** hole cell — which must lie in column `L`, in row `D`, or the path simply starts inside the hole:

```
answer = T(W,H) − P1 − P2 − P3
P1 = Σ_{p=L..R} Σ_{q=D..U} N(W−p, H−q)        # starts inside the hole
P2 = Σ_{q=D..U} g(L−1,q)·N(W−L, H−q)          # first enters at column L
P3 = Σ_{p=L..R} g(p,D−1)·N(W−p, H−D)          # first enters at row D
```
(The prefix counts `g(L−1,q)` / `g(p,D−1)` are exact: a monotone path ending in column `L−1`/row `D−1` can never reach the hole.)

- `P1` collapses to O(1) using two hockey-stick steps: `P(X,Y) := Σ_{u≤X,v≤Y} C(u+v+2,u+1) = C(X+Y+4,Y+2) − X − Y − 4`.
- `P2`/`P3` are single sums of length ≤ max(W,H) → **O(W+H)** total, fully vectorized with numpy (factorials built via a Hillis–Steele prefix-product scan; a pure-Python fallback exists if numpy is missing).

## Verification
- All 3 samples: `192`, `4519189`, `675935675` ✓
- 325 randomized cases vs. an independent O(W·H) brute-force DP ✓ (plus edge cases like hole = whole grid, 1×1 grid, hole touching borders)
- numpy path cross-checked against the pure-Python path on 400×400 random inputs ✓
- Runtime on max inputs (W=H=10⁶, worst-case loop lengths): **~0.5 s**