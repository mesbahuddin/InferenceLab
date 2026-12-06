Both sample tests pass and performance is fine (0.11s for N=300,000).

**Solution** (`solution.py`): counts occurrences with `Counter`, then finds the person with count-1 integer having the maximum value, printing `-1` if none exists.