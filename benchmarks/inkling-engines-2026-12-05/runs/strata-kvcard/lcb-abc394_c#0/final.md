Done. `solution.py` is written and verified.

**Approach:** The rule `WA → AC` is terminating (W-count strictly decreases) and non-overlapping (two `WA` occurrences can never overlap, since that would require position `i+1` to be both `A` and `W`), so it's confluent — any reduction strategy reaches the same unique normal form. This lets a left-to-right stack simulation work without tracking positions:

- `W`: push `W`
- `A`: push `A`, then repeatedly fix the tail — if the two chars ending at the current `A` are `WA`, replace them with `AC` and repeat (the inserted `A` can cascade left through further `W`s). Each step turns a `W` into an `A`, so the total work is O(n).
- anything else: push unchanged

**Verification:**
- All 3 samples pass (`ACCAC`, `ACC`, `WWWWW`)
- 20,000 random short strings (alphabet `W,A,C,B,X`, incl. non-`WAC` letters) match a naive leftmost-first simulation
- 300,000-char input runs in ~0.09s with an `WA`-free result