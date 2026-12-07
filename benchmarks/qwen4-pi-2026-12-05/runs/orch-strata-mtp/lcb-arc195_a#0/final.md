I wrote `solution.py` through the local agent and checked the code myself. The agent reports that it passes all 3 samples and agrees with a brute-force counter on 300 random small cases.

It finds the earliest-position match of B in A and the latest-position match: if B doesn't occur it prints No; otherwise it prints Yes exactly when the two matches differ, in O(N) time.