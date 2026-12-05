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
                out.append(255)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    if len(data) == 0:
        raise ValueError("empty frame")
    out = bytearray()
    i = 0
    while i < len(data):
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside data")
        i += 1
        end = i + code - 1
        if end > len(data):
            raise ValueError("code byte points past end")
        out += data[i:end]
        i = end
        if code != 0xFF and i < len(data):
            out.append(0)
    return bytes(out)
