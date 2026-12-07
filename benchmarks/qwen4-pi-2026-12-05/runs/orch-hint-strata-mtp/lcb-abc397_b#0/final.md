I've reviewed `solution.py`. It scans the string once from left to right, so it's fast enough for any input size here. It passes all 3 samples and also gives the right answers for "iii" (3), "ii" (2) and "oo" (2).

The first version printed 1 for "iii" instead of 3, and the agent fixed it in the next round; the "oo" → 4 I asked it to check was my mistake, since 2 is correct.