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
                # Max block size: emit 0xFF ("next block follows") and start a new block.
                out.append(0xFF)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the frame is malformed: a 0x00 byte inside the
    data, or a code byte that points past the end of the data.
    """
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside COBS frame")
        i += 1
        if i + code - 1 > n:
            raise ValueError("code byte points past the end of the frame")
        out += data[i:i + code - 1]
        i += code - 1
        if code != 0xFF and i < n:
            # A non-0xFF code implies a zero separator before the next block.
            out.append(0)
    return bytes(out)
