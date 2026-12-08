All 4 sample tests pass. 

**Solution** (`solution.py`): binary search on k with a difference-array feasibility check:
- `feasible(k)`: apply the first k queries as range increments via a diff array; check that cumulative coverage ≥ every element of `nums`.
- If not feasible with all queries → `-1`; else binary search for the minimal feasible k in O(log q · (q + n)), which handles the large hidden tests easily.