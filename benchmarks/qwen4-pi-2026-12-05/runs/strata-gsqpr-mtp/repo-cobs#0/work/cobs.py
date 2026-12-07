"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended.

    Data is split into blocks of consecutive non-zero bytes. Each block is
    prefixed by a code byte equal to ``len(block) + 1``. A code byte of 255
    (0xFF) means the block was full (254 non-zero bytes) and is *not*
    terminated by a zero, so the next block continues immediately. This keeps
    every code byte in the range 1..255, so long runs of non-zero bytes (longer
    than 254) are split into multiple 254-byte blocks instead of overflowing.
    """
    out = bytearray()
    block = bytearray()
    for b in data:
        if b == 0:
            # Emit code byte + the block, then start a new block.
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
            if len(block) == 254:
                # Block reached the maximum length: emit code 255 (no
                # terminating zero) and flush so the next code byte stays
                # within 1..255.
                out.append(255)
                out += block
                block.clear()
    # Final (possibly empty) block.
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ``ValueError`` for malformed input:
      * a 0x00 byte anywhere inside the data (COBS guarantees none remain), or
      * a code byte that points past the end of the data.

    ``decode(encode(x)) == x`` for every ``bytes x``.
    """
    # A valid COBS frame contains no 0x00 bytes; the delimiter is excluded.
    if 0 in data:
        raise ValueError("zero byte inside COBS data")

    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        end = i + code - 1
        if end > n:
            raise ValueError("code byte points past end of data")
        out += data[i:end]
        i = end
        # If the code is not 0xFF, a 0x00 terminated this block in the
        # original data -- but only when another block follows (i < n).
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)