All 3 samples pass, and the solution matches a brute-force DP on every string of length 1–13 (8,190 cases, zero mismatches).

**Final `solution.py`** — greedy in O(n):
- Walk through S, tracking the next character the result needs (`i`, `o`, `i`, ...).
- If the character matches, consume it and advance the expectation.
- If it doesn't match, insert the missing character (count +1); the current character then matches the following expected one, so the expectation cycles back unchanged.
- At the end, if the result so far has odd length (expectation is `o`), insert one trailing `o`.