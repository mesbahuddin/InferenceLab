I fixed `encode()` and wrote `decode()`, and all 6 tests now pass with `python -m unittest discover -s tests -t .`.

**`encode()`** crashed on long runs of non-zero bytes because it never closed a group at the COBS limit. Once a run passed 254 bytes, the length byte went over 255 and `bytearray.append` raised an error. It now closes the group at 254 data bytes with code `0xFF`, which means no zero follows. If the input ends exactly at the end of a full group, nothing more is added, so 254 non-zero bytes encode as `FF` + those bytes. That matches standard COBS.

**`decode()`** reads each code byte, copies the `code-1` bytes after it, and adds a `0x00` after every group except a `0xFF` group or the last group. It raises `ValueError` for:
- a zero byte anywhere in the frame, whether in a code position or in the data;
- a code byte that points past the end of the frame.

**How it's tested:** I added tests to `tests/test_cobs.py`:
- the standard COBS examples from Wikipedia, including the 254- and 255-byte edge cases, checked in both directions;
- long non-zero runs of 253 to 1000 bytes, including 300;
- 2000 random round-trips, which also check that the output has no zeros and stays within the overhead limit;
- a set of malformed frames that must raise `ValueError`.

**Decisions for you:**
- **Empty input:** `decode(b"")` returns `b""` without raising. `encode()` never produces an empty frame, so you could treat empty input as malformed instead. That's a one-line change if you want it to raise.
- **Change outside the code:** the test command in TASK.md failed as written, because `tests/` had no `__init__.py`. I added an empty `tests/__init__.py` so the command works.