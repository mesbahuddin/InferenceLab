Done. `solution.py` is written and verified.

**Approach**
- For each of the 4 diagonal directions `d1`, compute (via reverse-direction DP) the max consecutive run starting at each cell with the cyclic sequence rule (start `1`, then `2,0,2,0,...`), tracking cells whose first value equals phase `1` (for straight segments) — recursion internally needs phase `2`/`0` runs.
- For each cell containing `1` and each turn point `t ≥ 1` along the straight run, turn clockwise (`(dr,dc) → (dc,-dr)`) and continue in the new direction; total length = `t + suffix_run`. Straight segments (0 turns) are handled directly. Take the max over everything.

**Verification**
- Samples: all 4 pass (`5, 4, 5, 1`).
- Random small grids (1–5 × 1–5): matched a brute-force checker in 300 trials.
- 500×500 worst/dense cases run in ~0.4s.

One edge case worth noting: `t=0` turns (turn immediately at the start) are subsumed by straight segments in the new direction, so straight runs in every direction are checked.