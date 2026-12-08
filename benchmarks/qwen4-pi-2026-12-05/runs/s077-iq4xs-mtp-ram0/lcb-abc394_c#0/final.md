Done. `solution.py` uses a single left-to-right scan: when it finds `WA`, it replaces it with `AC` and cascades leftward over any immediately preceding `W`s (each such step consumes a `W`, so total work is O(n)).

- All 3 samples match expected outputs.
- Verified against a brute-force naive simulator on 500 random strings (alphabet {W,A,C}) — all passed.
- 300k-char worst-case input runs in ~0.1s.