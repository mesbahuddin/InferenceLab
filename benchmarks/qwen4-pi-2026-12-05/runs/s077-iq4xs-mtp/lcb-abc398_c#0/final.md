Both samples match (only line-ending differences), and the solution runs in ~0.08s for N=300,000. 

The solution in `solution.py`:
- Reads input fast via `sys.stdin.buffer`
- Counts occurrences with `Counter`
- Scans once for the largest value appearing exactly once, tracking its label (index + 1)
- Prints `-1` if none found (best_idx stays -1)

Done.