Done. The solution is in `solution.py`.

**Approach:** Instead of repeatedly scanning the string for the leftmost `WA`, process the input left-to-right with a stack, maintaining the invariant that the built prefix contains no `WA`. After appending each character, only the topmost pair can be a new `WA`; reducing it to `AC` can only create a new `WA` just to its left, so the algorithm cascades leftward from the end. Each reduction removes exactly one `W` (at most n total), and each character append costs O(1) plus reductions, giving O(n) overall — comfortably within limits for n = 3×10⁵.

**Verification:**
- All 3 samples match exactly.
- 150 random strings of length 60–200 (plus 2000 smaller ones) match a direct brute-force simulation of the specified leftmost-redex procedure.
- A 300,001-character adversarial input (`W`×300,000 + `A`) runs in ~0.1s.