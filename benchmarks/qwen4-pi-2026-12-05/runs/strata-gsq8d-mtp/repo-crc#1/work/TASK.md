# Task

crc.py should compute CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection, xorout 0), but its result does not match our device: the standard check value for b'123456789' is 0x29B1. Fix it. It must stay chainable: crc16_ccitt_false(b, crc16_ccitt_false(a)) == crc16_ccitt_false(a + b).
Then add two more functions with the same chainable signature (data, crc=<init>) -> int:
- crc16_xmodem(data, crc=0): CRC-16/XMODEM, check value 0x31C3
- crc16_kermit(data, crc=0): CRC-16/KERMIT (reflected, poly 0x1021 reflected = 0x8408, init 0), check value 0x2189
Results are always 16-bit unsigned ints.

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.
