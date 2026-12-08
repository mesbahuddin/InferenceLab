All samples pass. The solution is in `solution.py`:

- Each row is converted to a bitmask of its distinct values (100 bits max).
- Intersection count = popcount of AND of masks, compared against `k` — making each edge check O(1) with Python's `bit_count`.
- Union-Find builds components; result is the number of roots.

Total complexity: O(n² + n·m), trivially fast for n, m ≤ 100.