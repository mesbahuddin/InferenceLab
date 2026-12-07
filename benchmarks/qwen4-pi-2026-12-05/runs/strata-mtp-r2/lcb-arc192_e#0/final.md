Done. **`solution.py`** is complete and passes all 3 samples, a 300-case randomized stress test against brute-force DP, and edge cases, running in ~0.8s on worst-case inputs (W=H=10⁶).

**Approach** (O(W+H) time, O(W+H) memory):

1. **Full-grid total**: number of monotone (right/up) paths starting anywhere in the full `(W+1)×(H+1)` grid is `F = C(W+H+4, H+2) − (H+3) − (W+1)(H+2)`, derived from `f(x,y) = C(x+y+2, x+1) − 1` and two hockey-stick identities.

2. **Subtract paths touching the hole** `[L..R]×[D..U]`, classified by the *first* hole cell `e` of the path. After first touching `e`, the continuation is any unrestricted monotone path: `S(x,y) = C((W−x)+(H−y)+2, W−x+1) − 1`. Three cases for `e`:
   - **Path starts inside the hole** — summed in closed form over the whole rectangle via a 2D prefix of `C(a+b+2, a+1)` (essential, since the rectangle can have 10¹² cells).
   - **Entered from below** at `(x, D)` — prefix count is `C(x+D+1, x+1) − 1` (the prefix provably never touches the hole since all its y-coordinates are < D); loop over x.
   - **Entered from the left** at `(L, y)` — prefix count is `C(L+y+1, L) − 1`; loop over y.

   Answer = `F − (those sums)` mod 998244353.