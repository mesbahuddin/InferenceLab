Done. `solution.py` is complete and verified.

## Approach

**Key structural insight.** Group grid points by which side of the hole's boundaries they lie on: x‑bands `x<L`, `L≤x≤R`, `x>R` and y‑bands `y<D`, `D≤y≤U`, `y>U`. A valid path is a monotone staircase that never enters the hole rectangle `[L,R]×[D,U]`. Tracking which band-pair the path is in, one shows every valid path's band-sequence is a subsequence of one of exactly two "corner routes":

- **Route R**: `(0,0)→(1,0)→(2,0)→(2,1)→(2,2)` ⇒ the path lies in `L_R = [0,W]×[0,D-1] ∪ [R+1,W]×[D,H]`
- **Route L**: `(0,0)→(0,1)→(0,2)→(1,2)→(2,2)` ⇒ the path lies in `L_L = [0,L-1]×[0,H] ∪ [L,W]×[U+1,H]`

**Counting pieces** (all closed-form via factorials):
- `P(w,h)` = number of monotone paths contained in a `w×h` cell grid `= C(w+h+2, w+1) − w·h − w − h − 2` (derived from the endpoint-count identity `Q(x,y)=C(a+b+2,a+1)−1`, verified by DP).
- `N_R = P(W+1,D) + P(W−R,H−D+1) + Σ_{x=R+1}^{W} E(x,D−1)·S(x,D)` — the two rectangles are stacked, so paths using both are counted separately via the "gate" column (this was the mistake in my earlier attempts, where I subtracted instead of added).
- `N_L` symmetrically, with the gate rows `y ∈ [U+1,H]`.
- Overlap of the two routes = paths confined to a single band-pair ⇒ `P(L,D) + P(W−R,H−U)`.

**Answer** `= N_R + N_L − P(L,D) − P(W−R,H−U) (mod 998244353)`.

## Verification
- All 3 samples: `192`, `4519189`, `675935675` ✓
- 296 random small cases + 120 medium cases (values > MOD, exercising modular arithmetic) + 12 large DP checks (up to 260×260): **0 mismatches** against a brute-force DP.
- Worst case (`1000000 1000000 1 1 1 1`, both loops at ~10⁶ terms): **0.82 s**, ~40 MB peak (compact `array('q')` tables instead of Python-int lists, which would have cost ~144 MB).