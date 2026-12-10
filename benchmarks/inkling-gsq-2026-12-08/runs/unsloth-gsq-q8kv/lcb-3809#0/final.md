Done. `solution.py` is written and all 3 samples pass (3, 1, 2).

Approach: convert each row to a `set`, build edges between pairs whose distinct-element intersection has size ≥ k, then count connected components via iterative DFS. With n ≤ 100 this is O(n² · m), well within limits.