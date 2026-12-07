I checked all three fixes and they're in place. The agent reports all 12 tests passing (`Ran 12 tests … OK`); I read every changed file against TASK.md but didn't run the tests myself, since I can't run commands here.

- **Parsing and skipping:** `parse_line` now accepts negative and exponent values like `-1.5e-3` and `2E+4`, and still rejects `abc`, `1.2.3`, `nan` and `inf`. `parse_lines` returns `(records, skipped)` and doesn't count blank lines.
- **p95 and CLI:** p95 is now the ceil(0.95·n)-th smallest value; for example, 20 values give the 19th. `cli.py` prints `skipped N` as its last line. New tests for all of this are in `tests/test_new_features.py`.

The agent also left a demo file, `sample.log`, in the work folder, and added `tests/__init__.py`. You can delete `sample.log`.