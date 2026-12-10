Done. `solution.py` is written and passes the samples:

- For each character in S, insert the required alternating characters (i at odd positions, o at even) until the character can be placed at its earliest valid position.
- After processing all characters, if the total length is odd, append one more character.

Results on samples: `1.in` → 1, `2.in` → 2, `3.in` → 0 — all match. The greedy is O(n), so it's fine for the hidden larger inputs.