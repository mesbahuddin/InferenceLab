"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    for b in data:
        # Flush full blocks first: a block holds at most 254 data bytes,
        # since the code byte counts the byte that terminates the block.
        # A 0xFF code carries no implied zero, so the following block (or
        # the zero's own code byte) is emitted directly after it.
        if len(block) == 254:
            out.append(255)
            out += block
            block.clear()
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the frame is malformed: a zero byte appears in
    the data, or a code byte points past the end of the frame.
    """
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside COBS data")
        i += 1
        end = i + code - 1  # position of the code's implied zero/delimiter
        if end > n:
            raise ValueError("code byte points past the end of the frame")
        # Any zero byte in the payload would be a frame delimiter.
        if 0 in data[i:end]:
            raise ValueError("zero byte inside COBS data")
        out += data[i:end]
        # A non-final code byte stands for an implied zero byte, except
        # for the maximum code (0xFF), which carries no implied zero.
        if end != n and code != 0xFF:
            out.append(0)
        i = end
    return bytes(out)