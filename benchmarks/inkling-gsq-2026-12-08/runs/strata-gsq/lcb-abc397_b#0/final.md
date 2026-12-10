All three samples pass. `solution.py` implements a shortest-path (Dijkstra) DP over states `(i, next_expected)`:

- At each state, either insert the expected character (cost +1) or match `S[i]` if it equals the expected character.
- The answer is the cost to reach `(n, expected 'i')` — i.e., all of `S` matched and an even-length pattern completed (next expected char is `i` means an even number of characters used).

With ≤100 characters this is O(n log n), well within limits.