Done. `solution.py` contains the completed `Solution` class.

**Approach** (O(n) time, O(n) space):
- Parse `s` into blocks of `1`s and gaps of `0`s (leading/trailing gaps included).
- With `t = '1' + s + '1'`, a trade removes one block of `1`s surrounded by `0`s (a block of `s` not touching an end, or an end-block if that end has a `0`), then fills one `0`-block surrounded by `1`s.
- For each removable block `b` between gaps `gaps[b]` and `gaps[b+1]`:
  - Fill the merged gap (old gaps + removed block become one `0`-block): net gain `gaps[b] + gaps[b+1]`.
  - Or fill the best non-adjacent gap elsewhere: net gain `bestOther − blockLen`, computed via prefix/suffix max arrays.
- Answer = total `1`s + best gain (or 0 if no trade is possible/helpful).

**Verification**:
- Matches all 4 samples in `samples/samples.json`.
- Exhaustively verified against a brute-force enumeration of every valid trade for all binary strings up to length 14, plus 3000 random strings up to length 40 — no mismatches.
- Runs in ~11 ms on n = 10⁵, well within time limits.