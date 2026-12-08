Done. `solution.py` is in place:

- Parses each die into a value→count dictionary (with its face count K).
- For each of the ≤4950 pairs, iterates over the die with fewer *distinct* values and sums `cnt_i[v]*cnt_j[v]`, dividing by `K_i*K_j`.
- Runs in ~0.2 s on worst-case-size inputs (100 dice × 1000 faces), verified against a brute force on 200 random cases and matches both samples.