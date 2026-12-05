Done. `solution.py` reads the input, counts frequencies with `collections.Counter`, and among people whose integer occurs exactly once (unique), picks the one with the largest integer (all such integers are distinct, so the argmax is well-defined). Prints `-1` if none qualify.

Verified on both samples: `9` and `-1` as expected. Complexity is O(N).