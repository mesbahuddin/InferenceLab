I've written `solution.py`. It prints the right answers for all three samples (192, 4519189, 675935675).

- **Method:** It counts every path in the full grid that starts and ends outside the blocked rectangle, then subtracts the paths that pass through it. That takes time proportional to W+H.
- **Checks:** The local agent compared it against a brute-force grid count (`brute.py`) on 804 random small cases, including edge cases where the blocked rectangle touches the grid border, and they all matched. On the largest inputs (W = H = 10⁶) it ran in 0.75 s at worst. I read through the code to check the approach but didn't rerun any of this myself.

The agent also left some extra files in the folder: `brute.py`, `stress.py`, `big1.in` and `big2.in`.