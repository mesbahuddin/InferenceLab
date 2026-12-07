I fixed all three items in TASK.md. The local agent ran `python -m unittest discover -s tests -t .` and reported all 6 tests passing (the original 2 plus 4 new ones). I read every changed file against the task but didn't run the suite myself.

- **Parsing:** `parse_line` now accepts negative numbers and exponents, such as `-1.5e-3` and `2E+4`.
- **p95:** `summary` now returns the ceil(0.95·n)-th smallest value, counting from 1.
- **Bad lines:** `parse_lines` skips lines that don't parse and returns `(records, skipped)`. Blank lines are skipped but not counted.
- **CLI:** `cli.py` still prints one line per sensor and now ends with `skipped N`.

Two side effects: the agent added an empty `tests/__init__.py` because the test command failed with an import error without it, and it left an unused `import math` in `telemetry/stats.py`, which does no harm.