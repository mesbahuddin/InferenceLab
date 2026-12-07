All edge cases check out:
- `i` → `io` (len 2), insert 1 ✓
- `o` → `io` (len 2), insert 1 ✓
- `ii` → `ioio` (len 4), insert 2 ✓
- `oo` → `ioio` (len 4), insert 2 ✓
- `oi` → `ioio` (len 4), insert 2 ✓
- `ioioio` → already valid, insert 0 ✓

The solution is complete at `solution.py`. 

**Approach:** Find the shortest even-length target `ioio…io` containing `S` as a subsequence. Scan the pattern greedily, advancing a pointer into `S` whenever the pattern character matches. The position reached gives the minimal pattern length; round up to even, then subtract `|S|` for the insertion count. This runs in O(n).