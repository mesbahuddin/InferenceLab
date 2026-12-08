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
        elif len(block) == 254:
            out.append(0xFF)
            out += block
            block.clear()
            block.append(b)
        else:
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the frame is malformed: a 0x00 byte inside the
    data, or a code byte whose block extends past the end of the frame.
    """
    if 0 in data:
        raise ValueError("zero byte inside frame data")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        end = i + code - 1
        if end > n:
            raise ValueError("code byte points past the end of the frame")
        out += data[i:end]
        i = end
        # A code byte < 0xFF is followed by an implicit zero separator,
        # unless this is the final block.
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)
