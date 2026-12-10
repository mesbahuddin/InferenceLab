Done. `solution.py` reads the input, greedily finds the earliest and latest subsequence matchings of B in A, and prints `Yes` iff they differ (two distinct position sets), otherwise `No`.

- Early match = componentwise minimal positions, late match = componentwise maximal positions; if they're identical, every valid matching is forced to that unique set, so there's at most one matching.
- Runs in O(N + M), fine for N, M ≤ 2×10⁵.

All three samples produce the expected outputs (`Yes`, `No`, `No`).