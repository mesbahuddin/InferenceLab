Done. `solution.py` solves it greedily in O(n): place each character of S at the earliest position whose parity matches its required role (`i` at even index, `o` at odd index), then round the final length up to even. The answer is the final length minus |S|.

Verified against all three samples: 1, 2, 0 — all match.