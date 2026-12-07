I checked `solution.py` and it's correct and efficient. The local agent's test run passed all 3 samples, and a worst-case input (n = m = 100) took about 2 ms.

It turns each row into a set of its distinct values, links any two rows that share at least k of them, and counts the connected groups that result.