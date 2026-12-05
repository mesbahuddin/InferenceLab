All tests pass. The solution is in `solution.py`:

**Approach:** Simulate with a stack in a single O(n) pass. When reading `'A'`, pop the run of consecutive `'W'`s at the top of the stack (count = k), then push `'A'` followed by k `'C'`s — this exactly captures the cascading leftmost `WA → AC` replacements (k W's before an A become `A` + k `C`s). Other characters are pushed as-is.

**Verification:**
- All 3 sample tests match
- 2000 random strings checked against a naive brute-force simulation: all match
- Performance: 300,000-char worst-case inputs run in ~0.06s, output length equals input length as expected