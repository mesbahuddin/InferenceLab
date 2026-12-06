All samples pass. 

**Delivered `solution.py`:** builds a set for each row, checks all pairs (n ≤ 100, so ≤ 4950 pairs of small set intersections — fast enough), and unions nodes with `intersect ≥ k` using union-find with path halving, then counts distinct roots. Verified against all three sample tests: 3, 1, 2 — all OK.