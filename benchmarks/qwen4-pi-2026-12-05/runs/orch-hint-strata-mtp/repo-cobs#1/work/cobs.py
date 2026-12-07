"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    for b in data:
        if b == 0:
            if len(block) == 0xFE:
                # Block is full: code 0xFF means "no implicit zero follows",
                # so the zero must get its own explicit 0x01 code byte.
                out.append(0xFF)
                out += block
                out.append(0x01)
                block.clear()
            else:
                out.append(len(block) + 1)
                out += block
                block.clear()
        else:
            if len(block) == 0xFE:
                # Block is full (max 254 data bytes -> code 0xFF); flush it.
                out.append(0xFF)
                out += block
                block.clear()
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    if 0 in data:
        raise ValueError("zero byte in COBS frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        end = i + code - 1  # exclusive end of this block
        if code == 0 or end > n:
            raise ValueError("code byte points past end of frame")
        out += data[i:end]
        i = end
        if code != 0xFF and i < n:
            # Every group except the last is followed by an implicit zero.
            out.append(0)
    return bytes(out)
