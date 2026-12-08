Done. **`solution.py`** is complete and verified.

**Approach:** Since n can be 100 (astronomically many permutations) but k ≤ 10¹⁵, I can't enumerate. Instead I build the answer position by position:

- A memoized `count(o, e, need_odd)` computes how many valid completions exist given `o` odd / `e` even numbers still available and the parity required next (any same-parity number is equivalent, so counts suffice). Counts are capped at 4×10¹⁵ — safe since k ≤ 10¹⁵, so comparisons stay correct while arithmetic stays cheap.
- If `k > total count`, return `[]`.
- Otherwise, for each position, scan unused candidates in ascending order (only the required parity), subtract the completion count until `k` lands on a candidate, pick it, and flip the required parity.

Complexity is O(n²) with O(1) cached counts — instant even for n = 100.

**Verification:** All 3 samples pass, plus 500 randomized tests against a brute-force enumeration (n up to 8, including out-of-range k), and edge cases (n=1, k beyond total) all match.