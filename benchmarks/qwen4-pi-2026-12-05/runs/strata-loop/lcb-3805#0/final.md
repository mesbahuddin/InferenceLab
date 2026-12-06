Done. `solution.py` is complete and verified.

**Approach** (O(n)):
- Augment `t = '1' + s + '1'`. A trade removes an interior block of `'1'`s and fills the zero region it merges into; the removed block contributes net zero, so the gain equals the sum of the two zero-gaps adjacent to it.
- Filling any other zero run is provably never better (for the largest gap, some adjacent `'1'`-block is interior, and its gain `gap + gap' ≥ gap > gap − removed_block`).
- So the answer is `ones(s) + max(0, max(gaps[i] + gaps[i+1]))` over consecutive zero-run lengths in `t` — a single linear scan.

**Verification:**
- All 4 samples in `samples/samples.json` pass.
- 3000 random small strings match a brute-force simulation of all possible trades.
- Edge cases (`"0"`→0, `"1"`→1, all-zeros→0) correct; n = 10⁵ runs in ~5 ms.