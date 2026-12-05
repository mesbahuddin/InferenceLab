# Task

cobs.py implements Consistent Overhead Byte Stuffing for our UART framing. Two problems:
1. encode() crashes on frames with long runs of non-zero bytes (we send 300-byte sensor dumps with no zeros).
2. decode() is not written yet.
Fix encode() and implement decode() so they follow standard COBS exactly (the trailing 0x00 frame delimiter is NOT part of encode()'s output or decode()'s input). decode() must raise ValueError for malformed input: a zero byte inside the data, or a code byte that points past the end. decode(encode(x)) == x for every bytes x.

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.
