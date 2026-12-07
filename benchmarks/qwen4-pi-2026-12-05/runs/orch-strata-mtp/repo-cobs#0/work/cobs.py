"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. No 0x00 frame delimiter is appended."""
    out = bytearray()
    block = bytearray()
    just_ff = False  # last emitted block was a full 0xFF block
    for b in data:
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
            just_ff = False
        else:
            block.append(b)
            just_ff = False
            if len(block) == 254:
                out.append(0xFF)
                out += block
                block.clear()
                just_ff = True
    if block or not just_ff:
        out.append(len(block) + 1)
        out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without a 0x00 delimiter)."""
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("0x00 byte found in COBS frame")
        if i + code > n:
            raise ValueError("COBS code points past end of data")
        block = data[i + 1 : i + code]
        if 0 in block:
            raise ValueError("0x00 byte found inside COBS block")
        out += block
        i += code
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)
