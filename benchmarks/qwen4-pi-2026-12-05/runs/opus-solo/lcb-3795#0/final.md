I wrote `solution.py`, and it gives the expected answer on all 4 sample tests.

**How it works:** Each index can be handled on its own. Every query that covers an index can either be applied to it or skipped. So the index reaches zero once its starting value can be made by adding up some of the `val`s of the queries so far that cover it.

- For each index, the code keeps a bit pattern recording every total that can be built from the covering queries seen so far. A new covering query updates it with `reach |= reach << val`, and totals above the target are dropped.
- It finds the first query after which the target value can be built.
- The answer is the largest of those query counts across all indices. If any index can never be zeroed, it returns -1. Indices that start at 0 need no queries.

**Speed:** At most 10 indices × 1,000 queries, and each step is one operation on a number of about 1,000 bits. That should be well within the time limit, though I haven't tested it on large inputs.