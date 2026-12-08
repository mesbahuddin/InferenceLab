All three samples pass (outputs 1, 2, 0). The solution:

- Greedily embed `S` into the infinite pattern `ioioio...`, placing each character at the earliest compatible slot; a mismatched char skips one slot (which becomes an inserted character).
- Round the resulting length up to even and subtract `len(S)` for the answer.

Runs in O(|S|) time, well within limits for hidden tests up to length 100+. `solution.py` is complete and verified against `samples/`.