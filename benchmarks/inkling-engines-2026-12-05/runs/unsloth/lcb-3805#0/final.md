All checks pass. 

**Summary**

`solution.py` implements the optimal trade in O(n):

- Build maximal runs of the augmented-end logic: a choosable '1'-block is a maximal 1-run in `s` with 0-runs immediately on both sides (the augmented 1s make the first/last 1-runs unchoosable).
- For each such 1-run (length `L`), converting it to 0 yields a merged 0-run of length `left + L + right`; all other 0-runs keep their lengths.
- For each 1-run, the best second move is the longest 0-run in the resulting string: max of the merged run and the best zero-run excluding the two adjacent ones (computed with prefix/suffix max arrays over zero-run lengths).
- Answer = max(current ones, max over 1-runs of `ones + best_run - L`).

Verified: all 4 samples pass, plus 500 random-string cross-checks against a brute-force simulator.