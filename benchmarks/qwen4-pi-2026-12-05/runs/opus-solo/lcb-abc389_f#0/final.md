`solution.py` is written and passes all 3 samples (the outputs differ only by a trailing newline at the end of the file). It also matched a brute-force solver on 300 random tests, and ran a maximum-size input (N = 2×10⁵ contests, Q = 3×10⁵ queries) in about 0.8 s on CPython 3.14.

**How it works:** a higher starting rating never ends lower, so the final rating as a function of the starting rating only goes up. I store that function for every starting rating from 1 to 5×10⁵ in a Fenwick tree (a structure for fast prefix sums), as the differences between neighbouring values.

- **Each contest:** two searches down the tree find the range of starting ratings whose current rating is between L and R. A range update then adds 1 to all of them. Each contest takes O(log M), where M = 5×10⁵ is the largest rating.
- **Queries:** after all contests, one linear pass rebuilds the full table of final ratings, so each query is a direct lookup.