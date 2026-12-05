Done. The solution is in `solution.py`.

**Approach** (O(N + M)): Instead of counting subsequences (which can be astronomically many), I use a greedy characterization:
- `e[t]` = smallest end index such that `B[1..t]` is a subsequence of `A[1..e[t]]` (greedy left match).
- `s[t]` = largest start index such that `B[t..M]` is a subsequence of `A[s[t]..N]` (greedy right match).

There are at least two subsequences of A matching B **iff** for some `t`, `e[t] < s[t]` — meaning the greedy-left embedding and greedy-right embedding differ at position `t`, giving two distinct matchings (and vice versa, any two embeddings must first differ at some such `t`).

**Validation:**
- All 3 samples produce the expected output.
- 20,000 random cases matched a brute-force enumeration exactly.
- Worst cases at N = 2·10⁵ (all-equal sequences, no-match, many-embeddings) run in ~0.1s.