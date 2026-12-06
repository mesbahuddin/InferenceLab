Done. `solution.py` is written and passes all three samples plus extensive randomized testing.

## Approach

The grid is the rectangle `[0,W]×[0,H]` minus the hole `[L,R]×[D,U]`. A path is any monotone (right/up) walk between two blocks.

**Key quantities** (all `O(1)` with precomputed factorials):
- Paths ending at `(x,y)` starting anywhere: `F(x,y) = C(x+y+2, y+1) − 1`
- Paths starting at `(x,y)` ending anywhere NE: `E(x,y) = C((W−x)+(H−y)+2, H−y+1) − 1`

**Total paths in the full rectangle** (hockey-stick identities):
`C(W+H+4, H+2) − (H+3) − (W+1)(H+2)`

**Subtract paths that touch the hole**, decomposed by *(last cell before entering, entered cell)* — the first hole cell can only be entered from the west `(L−1,y) → (L,y)` or the south `(x,D−1) → (x,D)`, plus paths whose **start is already inside the hole** (that last term is easy to miss, and it's why the naive first-entry formula is wrong):

```
bad = Σ_{y=D..U} F(L−1,y)·E(L,y)   (if L≥1)
    + Σ_{x=L..R} F(x,D−1)·E(x,D)   (if D≥1)
    + Σ_{hole cells} E(x,y)        (closed form via two range binomial sums)
answer = total − bad
```

Cost: `O(W+H)` for the factorial table and `O((R−L)+(U−D))` for the two sums — all vectorized with numpy (factorials built by a blocked prefix-product fold so no 2M-step Python loop). A pure-Python fallback is included if numpy is missing; it also runs in ~0.5 s.

**Validation:** an `O(W·H)` DP brute force matched the closed form on 1000+ random and edge-heavy cases (`L=0`, `R=W`, `D=0`, `U=H`, degenerate holes, `W=0`/`H=0`), and the fast and fallback implementations agree at the `10^6` maximum. Runtime on max-size input: **0.3 s**.