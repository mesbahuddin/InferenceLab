All done. **`solution.py`** implements the memoized DFS approach:

- **States**: `(i, j, direction, turned)` — the longest valid segment starting at cell `(i, j)` moving in a given diagonal direction, with the clockwise-turn flag. The next expected value (`0` or `2`) is derived from the current cell's value, so it's implicit in the state.
- **Directions** are in clockwise order `↘ ↙ ↖ ↗`, so a 90° clockwise turn is `(d+1) % 4`, verified against the samples (e.g., sample 1 turns `↘` at (2,4) into `↙`).
- Each state transitions to at most 2 continuations (straight, or turn if unused), giving O(4·n·m·2) states.

Verification results:
- All 4 samples in `samples/samples.json` pass.
- 300 random grids cross-checked against an exhaustive path-enumeration brute force — all match.
- 500×500 grids run in ~0.3s, well within limits.