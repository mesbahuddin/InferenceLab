All samples pass. The solution in `solution.py`:

- **Approach**: Binary search on `k` (the number of queries processed). Monotonicity holds: if the array can be zeroed with the first `k` queries, applying more of those decrements still works.
- **Feasibility check** for a given `k`: use a difference array to compute how much each index can be decremented by the first `k` queries; feasible iff every index has total coverage ≥ its value.
- First checks `possible(len(queries))`; if not, returns `-1`, otherwise `bisect_left` finds the minimal `k` in `O(log q · (n + q))` time — efficient for the hidden tests.