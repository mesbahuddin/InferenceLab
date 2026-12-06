Done. The solution is in `solution.py` and passes all sample tests with strong performance margins:

- **All 3 samples**: exact match
- **300 randomized brute-force tests**: all pass  
- **Worst-case performance**: ~0.8s for N=200k, Q=300k queries

The algorithm uses a clever interval-based approach: for each contest, it binary-searches a Fenwick tree to find the contiguous range of starting ratings where that contest applies, then accumulates these intervals. Final answers are computed by counting interval coverage plus the initial rating.