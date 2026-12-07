I fixed `encode()` and wrote `decode()` in `cobs.py`, following standard COBS, and the test suite passes. The local agent reported 6 of 6 passing with `python -m unittest discover -s tests -t .`; I read the code and tests but didn't run them myself.

- **`encode()`:** it no longer crashes on long runs of non-zero bytes. A 300-byte sensor dump now encodes to 302 bytes. As the standard requires, no extra `0x01` is added after a full 255-byte final block.
- **`decode()`:** it raises `ValueError` on a zero byte inside the data or a code byte that points past the end. It also rejects empty input, since a valid frame always has at least one code byte.
- **Tests:** I added the standard published examples, the error cases, the 300-byte run, and 3,000 random inputs checking that `decode(encode(x)) == x` and that the output never contains a zero.
- **Extra file:** the agent added an empty `tests/__init__.py` because test discovery failed without it.