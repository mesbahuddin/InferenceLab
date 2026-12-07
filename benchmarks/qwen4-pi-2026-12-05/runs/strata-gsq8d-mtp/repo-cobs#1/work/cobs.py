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
            if len(block) == 0xFE:
                # Run limit: a code byte of 0xFF covers exactly 254 bytes.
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
        if code == 0:
            raise ValueError("zero byte inside COBS data")
        end = i + code
        if end > n:
            raise ValueError("code byte points past the end of the data")
        out += data[i + 1:end]
        if 0 in data[i + 1:end]:
            raise ValueError("zero byte inside COBS data")
        # A code byte other than 0xFF means a zero byte separated the
        # current block from whatever follows it.
        if code != 0xFF and end < n:
            out.append(0)
        i = end
    return bytes(out)