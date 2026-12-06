The diff only shows a missing trailing newline in the sample file — contents match exactly. Everything checks out.

**Summary of the solution** (`solution.py`):

- Each column is an independent stack (blocks only move vertically), linked solely by the global "bottom row full → clear" rule.
- The bottom row first becomes full at time `M−1` where `M = max_x(min Y in column x)`, so the first clear happens at step `F₁ = M`, removing every column's bottom block. Inductively, the rank-*k* block (counting from the bottom within its column) of every column reaches row 1 at time `max_x(y_k(x)) − 1 = F_k − 1`, so rank-*k* blocks are removed at step `F_k`.
- This chain continues only while every column still has a rank-*k* block, i.e. while `k ≤ c_min` (minimum column size). If any column is empty (`c_min = 0`), the bottom row never fills and nothing is ever removed.
- So block *i* with column-rank *k* exists at time `T+0.5` iff `k > c_min` or `T < F_k`, where `F_k` = max Y among all rank-*k* blocks.

Verified against both samples and 1000+ randomized trials against a brute-force simulator; runs in ~0.2s on max-size inputs (O(N log N + Q)).