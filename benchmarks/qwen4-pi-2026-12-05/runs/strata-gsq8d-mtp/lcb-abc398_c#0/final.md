Both samples pass. The solution:

- **`solution.py`** reads N integers, counts occurrences with `Counter` (O(N)), then picks the person with count 1 having the largest value (bytes comparison avoids double conversion where possible — actually it converts each unique-checked value once via `int`). Prints the 1-indexed label, or `-1` if none qualify.

This runs in O(N) time and memory, fine for N up to 3×10⁵ and well within limits for larger hidden tests.