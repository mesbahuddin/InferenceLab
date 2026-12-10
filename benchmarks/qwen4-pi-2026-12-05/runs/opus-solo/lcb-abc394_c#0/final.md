I wrote the solution to `solution.py`, and it gives the expected output on all three samples. It also matched a direct simulation of the procedure on 300 random strings.

**How it works:** the program reads the string once from right to left. Whenever it finds `W` followed by `A`, it changes them to `AC`. The new `A` can then pair with a `W` just to its left, and the right-to-left scan catches that on its next step. So a run like `WWWA` turns into `ACCC` in one pass. Each character is looked at once, so it is fast enough for strings of 3×10⁵ characters.

My first automated check reported all three samples as failing, but that was a fault in the checking script, not the program. When I printed the program's output next to each expected file, they were identical.