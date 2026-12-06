Done. `solution.py` reads N and the list via `sys.stdin.buffer`, counts occurrences with `Counter`, then finds the unique-valued person with the largest integer (comparing raw byte tokens works correctly here since they're space-separated positive integers with no leading zeros).

Verified:
- Sample 1 → `9` ✓, Sample 2 → `-1` ✓ (the only diff vs `.out` is the expected file's missing trailing newline)
- N=1 edge case → `1` ✓
- N=300,000 runs in ~0.1s ✓