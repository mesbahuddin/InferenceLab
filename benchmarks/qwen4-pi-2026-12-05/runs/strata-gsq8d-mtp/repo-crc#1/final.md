Done. All tests pass.

**What was wrong in `crc.py`:** the old implementation was a reflected (LSB-first) algorithm using poly `0x1021` — that's CRC-16/CCITT (XModem-style bit order) applied incorrectly. CRC-16/CCITT-FALSE requires **MSB-first** processing (bytes XORed into the high byte, shifts left).

**Changes in `crc.py`:**
- Added shared helpers `_crc16_msb` (non-reflected) and `_crc16_lsb` (reflected), both masking to 16 bits so results are always unsigned 16-bit ints.
- `crc16_ccitt_false(data, crc=0xFFFF)` → MSB-first, poly `0x1021`, check value `0x29B1` ✓
- `crc16_xmodem(data, crc=0)` → MSB-first, poly `0x1021`, check value `0x31C3` ✓
- `crc16_kermit(data, crc=0)` → reflected poly `0x8408`, init 0, check value `0x2189` ✓

All are chainable since none use xorout — feeding the previous CRC as the initial state is equivalent to concatenating the data (verified by tests).

**Tests (`tests/test_crc.py`):** kept the empty-input test, added check values, 16-bit range, chainability (`fn(b, fn(a)) == fn(a+b)`), and incremental chaining. Also added `tests/__init__.py` so `unittest discover` works.