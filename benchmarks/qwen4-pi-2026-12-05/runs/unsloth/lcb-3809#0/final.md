All 3 sample tests pass. 

**solution.py**: Converts each `properties[i]` into a bitset mask (values ≤ 100), then for each pair computes the number of distinct common values via `bin(mask_i & mask_j).count("1")` and unions nodes with ≥ k common values using union-find. With n ≤ 100 this is ~5000 pair comparisons — efficient enough for hidden tests.