All three samples pass. The solution is O(n) — a single greedy pass building the target pattern "ioio...": whenever a character matches the next expected position, advance; otherwise insert one char (cost 1) and consume two positions. A final trailing insert handles odd length.

`solution.py` is complete and correct.