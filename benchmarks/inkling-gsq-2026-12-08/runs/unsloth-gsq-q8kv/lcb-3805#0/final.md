Done. `solution.py` contains the completed `Solution` class:

**Approach** (O(n)):
- Parse the run structure of `s`. Baseline: no trade → count of `1`s.
- A trade must first deactivate a maximal `1`-run surrounded by `0`s (interior `1`-runs; ones merged with the augmented end `1`s are ineligible). This merges the adjacent `0`-runs into one big `0`-run.
- The second step flips any `0`-run surrounded by `1`s: either the merged run (`left + deactivated + right`) or any other `0`-run not adjacent to the deactivated one (computed with prefix/suffix maxes).
- Result = `ones - L + max(best flip)`, taking the max over all eligible `1`-runs and the no-trade baseline.

**Verification**:
- All 4 sample tests pass.
- Simulated brute force over ~3000 random strings (length 1–12) matches exactly.
- 10 random 100,000-char strings run in ~0.015s each.