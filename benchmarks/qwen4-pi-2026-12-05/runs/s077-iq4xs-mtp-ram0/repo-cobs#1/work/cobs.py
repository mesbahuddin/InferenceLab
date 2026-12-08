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
            if len(block) == 254:
                # A code byte is at most 0xFF, so a run of non-zero
                # bytes is split into 254-byte blocks with 0xFF codes.
                out.append(0xFF)
                out += block
                block.clear()
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError for malformed input: a zero byte inside the
    data, or a code byte that points past the end of the data.
    """
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        code = data[i]
        i += 1
        if code == 0:
            raise ValueError("zero byte inside COBS frame data")
        end = i + code - 1
        if end > n:
            raise ValueError("code byte points past end of data")
        out += data[i:end]
        i = end
        # An implicit zero follows this block unless the code byte is
        # 0xFF (block continuation) or we are at the end of the frame.
        if code < 0xFF and i < n:
            out.append(0)
    return bytes(out)
