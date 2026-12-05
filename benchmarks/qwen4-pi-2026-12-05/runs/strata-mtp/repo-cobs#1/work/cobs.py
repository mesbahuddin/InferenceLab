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
            if len(block) == 0xFF - 1:
                # Block is full (254 bytes): emit code 0xFF (no zero follows)
                # and start a new block.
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
        i += 1
        end = i + code - 1  # one-past-last index of this block's payload
        if end > n:
            raise ValueError("code byte points past the end of the frame")
        out += data[i:end]
        i = end
        if i < n and code != 0xFF:
            # An implicit zero was stuffed between blocks.
            out.append(0)
    return bytes(out)