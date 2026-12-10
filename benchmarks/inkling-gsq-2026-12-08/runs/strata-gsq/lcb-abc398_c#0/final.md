Done. `solution.py` reads N and the array, counts occurrences of each value, and among positions whose value occurs exactly once picks the one with the largest value (unique since such values are distinct). Prints `-1` if none qualify. Verified against both samples (`9` and `-1`).

Complexity: O(N) time, O(N) space — handles N up to 3×10^5 easily.