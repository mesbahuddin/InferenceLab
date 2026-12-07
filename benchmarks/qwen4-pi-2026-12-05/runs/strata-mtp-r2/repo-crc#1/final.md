All requirements are met. Here's a summary of what I did.

## Problem
`crc16_ccitt_false` used a **reflected** (LSB-first) loop — `crc & 1` / `crc >> 1` — but XOR'd nothing into the high byte and paired it with the **non-reflected** poly `0x1021`. That mismatch produced `0x1DBA` instead of the CCITT-FALSE check value `0x29B1`.

## Fixes in `crc.py`
Rewrote the three functions so they all share the chainable `(data, crc=<init>) -> int` signature and return 16-bit unsigned ints:

- **`crc16_ccitt_false(data, crc=0xFFFF)`** — MSB-first (no reflection): `crc ^= b << 8`, then shift left testing bit `0x8000`, masking with `0xFFFF` each step. Check value → `0x29B1`. ✅
- **`crc16_xmodem(data, crc=0x0000)`** — same MSB-first structure, init 0. Check value → `0x31C3`. ✅
- **`crc16_kermit(data, crc=0x0000)`** — reflected: `crc ^= b`, shift right testing bit `1`, poly `0x8408`. Check value → `0x2189`. ✅

All three satisfy the chainable property `fn(b, fn(a)) == fn(a + b)` (verified over 200 random splits each).

## Test-discovery fix
The task's command `python -m unittest discover -s tests -t .` failed with `ImportError: Start directory is not importable` because `tests/` had no `__init__.py` (required when the top-level dir `-t .` differs from the start dir). Added an empty `tests/__init__.py`.

## Tests
Expanded `tests/test_crc.py` (kept the original `test_empty` for CCITT) with per-function check-value, empty-input, 16-bit-range, and chainable tests (both a fixed case and 200 randomized cases).

## Result
`python -m unittest discover -s tests -t .` → **15 tests, all OK**.