Done. Here's what I fixed and added:

## The bug
`crc.py` used a **reflected/LSB-first** loop (checking `crc & 1`, shifting right) with poly `0x1021` — that's the wrong algorithm for CRC-16/CCITT-FALSE, which is **MSB-first / non-reflected**.

## Changes in `crc.py`
- **`crc16_ccitt_false`** — rewrote to the correct MSB-first algorithm: XOR the byte into the high byte (`crc ^= b << 8`), then shift left and conditionally XOR `0x1021`. Now produces the standard check value `0x29B1` for `b"123456789"`.
- **`crc16_xmodem`** (new) — same MSB-first structure but `init=0`; check value `0x31C3`.
- **`crc16_kermit`** (new) — reflected/LSB-first with reflected poly `0x8408`, `init=0`; check value `0x2189`.

All three keep the same chainable signature `(data, crc=<init>) -> int`, mask to 16-bit unsigned on every step, and satisfy the chainability invariant `fn(b, fn(a)) == fn(a + b)` (verified, including byte-by-byte incremental chaining).

## Tests
Expanded `tests/test_crc.py` to cover empty inputs, all three check values, 16-bit range, and chainability for each function. Added `tests/__init__.py` so `unittest discover` can import the package. All 11 tests pass:

```
python -m unittest discover -s tests -t .
Ran 11 tests in 0.000s  OK
```