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
                # Block is full: code 0xFF means "no zero here, keep going".
                out.append(0xFF)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        if code == 0:
            raise ValueError("zero byte inside COBS frame")
        if code - 1 > n - i:
            raise ValueError("code byte points past the end of the frame")
        block = data[i:i + code - 1]
        if 0 in block:
            raise ValueError("zero byte inside COBS frame")
        out += block
        i += code - 1
        # Any code other than 0xFF is followed by an implied zero byte,
        # unless the frame has already ended.
        if i < n and code != 0xFF:
            out.append(0)
    return bytes(out)