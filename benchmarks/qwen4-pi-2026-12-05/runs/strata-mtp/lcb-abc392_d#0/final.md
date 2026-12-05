Done. `solution.py` is complete and passes both samples:

- **Approach**: For each die, build a face→count dictionary (using raw byte tokens as keys for fast hashing). For every pair, iterate over the die with fewer distinct faces and accumulate `cnt_i(v) * cnt_j(v)`, dividing by `K_i * K_j` to get the match probability; track the maximum.
- **Complexity**: O(Σ pairs of min(distinct faces)) ≈ at most a few million dict lookups in the worst case — runs in ~0.3s on worst-case-sized inputs (N=100, total K=10⁵).
- **Output**: printed with 15 decimal places, well within the 10⁻⁸ tolerance.