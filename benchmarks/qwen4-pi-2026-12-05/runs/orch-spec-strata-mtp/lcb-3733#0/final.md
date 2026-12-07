I checked `solution.py`, and I think it's correct and fast enough to submit.

- **Correctness:** it passes all 4 samples. It also matched a separate brute-force solver on 400 random small grids with no mismatches. I confirmed that the clockwise turn order agrees with Example 1 and that the turn cell is counted only once.
- **Speed:** it doesn't use recursion and took about 0.17 s at most on 500×500 grids, including a pattern that produces a 500-long segment. These results come from the local agent's reports. I read the code but couldn't run anything myself.