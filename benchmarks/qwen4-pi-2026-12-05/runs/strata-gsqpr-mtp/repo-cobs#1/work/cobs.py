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
                # Run of non-zero bytes is full: emit a 0xFF continuation code.
                out.append(255)
                out += block
                block.clear()
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError on malformed input: a zero byte inside the data,
    or a code byte that points past the end.
    """
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside COBS data")
        if i + code > n:
            raise ValueError("code byte points past end of data")
        out += data[i + 1 : i + code]
        i += code
        if i < n:
            # code < 255 implies a zero delimiter was here and has been stripped;
            # code == 255 means the run continues with no zero.
            if code != 255:
                out.append(0)
    return bytes(out)