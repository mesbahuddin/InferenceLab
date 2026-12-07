"""Consistent Overhead Byte Stuffing (COBS)."""

# Longest run of data bytes a single COBS block may carry.  A block of 254
# bytes gets the code byte 0xFF, which means "no zero byte follows this
# block" and lets arbitrarily long runs of non-zero data be split up.
MAX_BLOCK = 254


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended.

    The data is split into blocks of at most MAX_BLOCK bytes.  Each block is
    preceded by a code byte equal to ``len(block) + 1``; the code byte of a
    block that is *not* the last one normally stands for the zero byte that
    terminated it.  A full 254-byte block uses the reserved code 0xFF, which
    means "no zero follows", so such a run is simply continued in the next
    block and an empty block is inserted where a real zero had to be carried.
    """
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        # Collect the next block: up to MAX_BLOCK bytes, stopping at a zero.
        start = i
        while i < n and data[i] != 0 and i - start < MAX_BLOCK:
            i += 1
        block = data[start:i]
        out.append(len(block) + 1)
        out += block

        if i < n and data[i] != 0:
            # The block is full (0xFF code, "no zero follows") and the run of
            # non-zero bytes continues: the next block just carries on.
            continue

        if i >= n:
            # End of the data; the code byte written above terminates the frame.
            break

        # data[i] == 0: a zero separates this block from what follows.
        i += 1
        if len(block) == MAX_BLOCK:
            # 0xFF suppressed the implied zero, so an empty block carries it.
            out.append(1)
        if i == n:
            # The decoder only emits a zero between two blocks, so the frame
            # needs one more (empty) block to reproduce a trailing zero.
            out.append(1)
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the frame is malformed: if it contains a zero byte,
    or if a code byte refers to data past the end of the frame.
    """
    if 0 in data:
        raise ValueError("zero byte inside the frame data")

    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        end = i + code - 1
        if end > n:
            raise ValueError(
                "code byte 0x%02x at offset %d points past the end of the frame"
                % (code, i - 1)
            )
        out += data[i:end]
        i = end
        # Every block except the last one is followed by an implied zero byte,
        # unless its code byte is 0xFF (a full 254-byte block).
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)