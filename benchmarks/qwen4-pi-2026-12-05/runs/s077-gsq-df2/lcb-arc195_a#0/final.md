Done. The solution is in `solution.py`.

**Approach:** Counting subsequences directly would be O(N·M) or huge counts. Instead, note that two distinct position-tuples match B iff the greedy **leftmost** match differs from the greedy **rightmost** match (leftmost = lexicographically smallest position tuple, rightmost = largest — if ≥2 distinct tuples exist, min ≠ max).

Implementation:
- Store sorted position lists per value in `A` (dict).
- Greedy forward pass: for each `B_j`, binary-search the next occurrence at/after the current position.
- Greedy backward pass symmetrically.
- If the forward pass fails → `No`; else print `Yes` iff the two match tuples differ.

Complexity: O(N + M log N), verified:
- All 3 samples produce correct output.
- 300 random tests against brute-force enumeration all pass.
- Worst-case input (N=2·10⁵, M=10⁵) runs in ~0.1s.