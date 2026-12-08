Done. `solution.py` is complete:

- **Approach**: For each pair of dice, the probability of matching numbers is `Σ_v cnt_i[v]·cnt_j[v] / (K_i·K_j)`. Build a `Counter` per die, then for each of the ≤4950 pairs compute the dot product by iterating the die with fewer distinct values (total work ≈ Σ min(K_i,K_j) over pairs, ≤ ~5×10⁶ operations).
- **Verified**: Both samples pass exactly; a worst-case random input (100 dice × 1000 faces, sum K = 10⁵) runs in ~0.27s.