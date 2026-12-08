All three samples pass. The solution uses a greedy approach: walk through the target pattern "ioioio..." (where position k is 'i' if even, 'o' if odd), matching each character of S to the nearest valid pattern position, counting insertions needed for parity fixes, and ensuring the final length is even.

`solution.py`:
- Runs in O(n) time, handling inputs up to length 100 efficiently.
- Reads from stdin and writes the minimum insertions to stdout.