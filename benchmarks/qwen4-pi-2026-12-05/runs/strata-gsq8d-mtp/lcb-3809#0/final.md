All samples pass and the worst-case timing test (100 arrays × 100 values, all sharing values, k=1) runs in ~16ms.

**Solution approach** (`solution.py`):
- Build value → index posting lists (values are 1..100, so at most 100 buckets).
- For each value bucket, increment a shared-count for every pair of indices containing it — this computes `intersect` counts for all pairs in O(n · m) work plus pair updates only for values actually shared.
- Union-find connects pairs with shared count ≥ k, then count roots.

This is efficient even for the max constraints since each node's array contributes at most m entries to bucket updates, and pairs are only enumerated for co-occurring values.