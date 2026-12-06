"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    for b in data:
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
            if len(block) == 254:
                # A code byte can express at most 254 data bytes per block,
                # so flush before the block grows past the code-byte range.
                out.append(len(block) + 1)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError for malformed input: a zero byte inside the frame,
    or a code byte that points past the end of the frame.
    """
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside frame data")
        i += 1
        end = i + code - 1  # exclusive end of this block's data
        if end > n:
            raise ValueError("code byte points past end of frame")
        for j in range(i, end):
            b = data[j]
            if b == 0:
                raise ValueError("zero byte inside frame data")
            out.append(b)
        # A code < 255 encodes the position of the next 0x00 delimiter, so an
        # implicit zero follows unless this is the final block. Code 255 means
        # "no delimiter" (used for blocks of the full 254 data bytes).
        if end < n and code != 255:
            out.append(0)
        i = end
    return bytes(out)
