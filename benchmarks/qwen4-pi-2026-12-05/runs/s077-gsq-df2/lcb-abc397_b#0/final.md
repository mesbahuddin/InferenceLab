All three sample tests pass, and edge cases check out:

- `solution.py` implements greedy subsequence matching: scan `S` against the implicit pattern `ioioio...` (1-indexed: `i` at odd positions, `o` at even). For each character, skip pattern positions until it matches, then consume. The minimum valid length is the last matched position rounded up to even, and the answer is that length minus `len(S)`.
- Test results: `ioi` → 1 ✓, `iioo` → 2 ✓, `io` → 0 ✓, plus `i` → 1 and `i`×100 → 100 (needs an `o` after each).
- The algorithm runs in O(|S|) time, well within limits for length-100 (or larger) inputs.