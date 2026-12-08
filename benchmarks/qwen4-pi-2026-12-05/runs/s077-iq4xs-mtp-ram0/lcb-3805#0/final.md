**Delivered:** `solution.py` in the task folder.

**Reasoning**
- In `t = '1' + s + '1'`, the removable block must be a maximal run of `'1'`s with `'0'` on both sides, i.e. a run of `s` that doesn't touch either end of `s` (otherwise it's adjacent to an augmented `'1'`).
- After zeroing that run, the best fill is the entire merged zero block around it (left zeros + run + right zeros), since filling more is never worse. Original `'1'`s in that region were exactly the run, so the net gain is `leftZeros + rightZeros` (trailing/leading zeros of `s` count too, because the augmented `'1'`s bound them).
- Answer = `count('1') + max(0, max over valid runs of leftZeros + rightZeros)` — O(n) time, O(#runs) extra space.

**Validation**
- All 4 samples pass (`"01"→1`, `"0100"→4`, `"1000100"→7`, `"01010"→4`; note `input` is JSON-per-line, so values are parsed).
- Matches an exhaustive brute force over all trades for every binary string up to length 10 and 5000 random strings up to length 8 — 0 mismatches.
- Edge cases (`"0"`, `"1"`, all-zeros, all-ones) correct; runs on 10^5–5·10^6 inputs in well under a second.