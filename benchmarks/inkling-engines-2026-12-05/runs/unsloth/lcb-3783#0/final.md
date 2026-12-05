Done. `solution.py` is written and verified.

**Approach:** Greedy construction in lexicographic order. At each position, iterate candidate numbers ascending; for each one, count the number of valid completions using an O(1) formula (for a given multiset of remaining odds/evens and a required starting parity, the parity pattern is forced, so completions = `odds! * evens!` if the counts fit, else 0). If `k` falls inside that count, pick the candidate; otherwise subtract the count and continue. Uses big integers for factorials, so n=100 with k up to 10^15 is handled in microseconds.

**Verification:** All 3 samples pass, and a brute-force comparison over all permutations for n=1..7 and k=1..200 matches exactly. Hidden-style timing check (n=100, k=10^15) completes instantly.