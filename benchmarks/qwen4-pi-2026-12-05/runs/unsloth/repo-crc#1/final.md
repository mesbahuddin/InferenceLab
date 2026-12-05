All tests pass. Done.

**What I did:**

1. **Fixed `crc.py`** — the bug: `crc16_ccitt_false` used a *reflected* (LSB-first) algorithm with poly 0x1021, but CRC-16/CCITT-FALSE is a *non-reflected* (MSB-first) CRC. Rewrote it to XOR the byte into the high byte and shift left with poly 0x1021, init 0xFFFF, xorout 0. Now `crc16_ccitt_false(b"123456789") == 0x29B1`, and chainability holds by construction (`fn(b, fn(a)) == fn(a + b)`).

2. **Added the two new functions** with the same chainable signature:
   - `crc16_xmodem(data, crc=0)` — poly 0x1021, init 0, MSB-first → check value `0x31C3`
   - `crc16_kermit(data, crc=0)` — reflected, poly 0x8408, init 0 → check value `0x2189`
   
   All inputs/outputs are masked to 16-bit unsigned ints.

3. **Expanded `tests/test_crc.py`** — check values for all three CRCs, empty-input init values, chainability (verified against `fn(a + b)` with random data), and 16-bit range checks.

4. Added `tests/__init__.py` (required for `unittest discover -s tests -t .` to work here).

```
Ran 4 tests ... OK
```