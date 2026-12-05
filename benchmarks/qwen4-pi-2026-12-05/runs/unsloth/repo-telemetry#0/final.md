All done, tests pass (added `tests/__init__.py` so discovery works).

- **telemetry/parse.py**: value regex now accepts negatives and exponents (`-1.5e-3`, `2E+4`); `parse_lines` skips blank and unparseable lines, returning `(records_tuple, skipped)` where `skipped` counts only non-blank skipped lines.
- **telemetry/stats.py**: p95 is now nearest-rank: `v[ceil(0.95*n) - 1]`.
- **telemetry/cli.py**: unpacks the tuple and prints `skipped N` as its last line (verified end-to-end: skipped 1, stats correct).
- **tests/test_telemetry.py**: added tests for negative/exponent parsing, nearest-rank p95, and skip behavior; all 5 tests pass.