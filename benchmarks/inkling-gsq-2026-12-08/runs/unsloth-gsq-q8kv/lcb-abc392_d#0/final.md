Both samples pass. The solution:

- Each die stores a `Counter` of face values and `K_i`.
- For each pair `(i, j)`, the probability of matching is `sum_x c_i(x)·c_j(x) / (K_i·K_j)`.
- Iterating the smaller dict per pair keeps it fast (well within limits for N ≤ 100, total faces ≤ 1e5).

Results:
- `samples/1.in` → `0.333333333333` (matches 0.333333333333333)
- `samples/2.in` → `0.666666666667` (matches expected)