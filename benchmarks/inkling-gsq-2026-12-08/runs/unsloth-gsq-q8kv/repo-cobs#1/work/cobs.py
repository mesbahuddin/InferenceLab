"""Consistent Overhead Byte Stuffing (COBS)."""

MAX_BLOCK = 254  # a block must leave room for its code byte (max code 255)


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()

    def flush():
        out.append(len(block) + 1)
        out.extend(block)
        block.clear()

    for b in data:
        if b == 0:
            if block:
                # non-empty block: the 0x00 separator is implied by the boundary
                flush()
            else:
                # empty block marks a zero byte (consecutive zeros, or a zero
                # right after a full-block flush)
                out.append(1)
        else:
            block.append(b)
            if len(block) == MAX_BLOCK:
                # flush before the code byte would exceed 255
                flush()

    # always emit the final block, even if empty, so decode can tell the
    # input ends here (and trailing zeros are preserved)
    flush()
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("code byte 0x00 is invalid")
        if i + code > n:
            raise ValueError("code byte points past the end of the data")
        block = data[i + 1:i + code]
        if any(b == 0 for b in block):
            raise ValueError("zero byte inside encoded block")
        out.extend(block)
        i += code
        if i < n and code < 255:
            # a non-full block followed by more bytes implies a 0x00 separator
            out.append(0)
    return bytes(out)
