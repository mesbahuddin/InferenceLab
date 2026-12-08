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
                out.append(0xFF)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the data contains a zero byte or a code
    byte that points past the end of the input.
    """
    if 0 in data:
        raise ValueError("zero byte found in COBS frame data")
    result = bytearray()
    pos = 0
    while pos < len(data):
        code = data[pos]
        pos += 1
        skip = code - 1
        if pos + skip > len(data):
            raise ValueError("code byte points past end of data")
        result.extend(data[pos:pos + skip])
        pos += skip
        if pos < len(data) and code != 0xFF:
            result.append(0)
    return bytes(result)
