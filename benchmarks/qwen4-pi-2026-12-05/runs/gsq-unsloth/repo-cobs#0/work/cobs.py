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
            if len(block) == 254:
                # A code byte can only express runs up to 254 bytes;
                # flush a full block so we never overflow the code byte.
                out.append(0xFF)
                out += block
                block.clear()
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the input is malformed: a zero byte inside the
    data, or a code byte that points past the end of the input.
    """
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        if code == 0:
            raise ValueError("zero byte inside encoded data")
        if i + code - 1 > n:
            raise ValueError("code byte points past end of data")
        out += data[i:i + code - 1]
        i += code - 1
        if code < 0xFF and i < n:
            # This block was followed by a zero byte in the original data,
            # which the code byte itself replaced.
            out.append(0)
    return bytes(out)