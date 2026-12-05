All three samples pass.

`solution.py` — greedy: walk S against the alternating `ioio...` pattern, counting characters that must be skipped (inserted around), then add 1 if the resulting length is odd. O(n), handles n up to 100 (and far larger).