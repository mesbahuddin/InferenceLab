# Task

The telemetry package summarises sensor log lines like `2026-12-05T10:00:00Z sensor=temp1 value=21.5`.
1. parse_line() rejects valid values: negatives and exponents such as -1.5e-3 or 2E+4 must parse.
2. summary() reports the wrong p95. It must be the nearest-rank 95th percentile: the ceil(0.95 * n)-th smallest value (1-based).
3. parse_lines(lines) currently raises on the first bad line. Change it to skip lines that do not parse (blank lines included) and return a tuple (records, skipped) where skipped is the number of non-blank lines it skipped. Update cli.py, which calls it, to keep working and to print `skipped N` as its last line.
Run the existing tests and keep them passing.

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.
