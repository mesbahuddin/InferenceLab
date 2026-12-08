Done. `solution.py` is in the folder and the workspace is clean.

**Key insight:** Instead of counting subsequences (DP, O(N·M) — far too slow), note:

- The greedy forward scan produces the componentwise **minimal** embedding `L`.
- The greedy backward scan produces the componentwise **maximal** embedding `R`.
- Every embedding `E` satisfies `L ≤ E ≤ R` componentwise. So if `L == R`, that embedding is unique → answer `No`. If `L != R`, they are two distinct embeddings → answer `Yes`.

So: if either greedy fails, B isn't a subsequence → `No`; otherwise print `Yes` iff `L != R`. Runs in **O(N)** time, O(N) memory — ~0.1 s on N = 2·10⁵.

**Verification:**
- All 3 samples pass.
- 4000 randomized cases cross-checked against an O(C(N,M)) brute force — no mismatches.
- Large stress tests (all-equal, random unique, single-element B, binary alphabet) all ~110–130 ms including interpreter startup.