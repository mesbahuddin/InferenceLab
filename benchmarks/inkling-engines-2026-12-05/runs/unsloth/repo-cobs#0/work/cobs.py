"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray([0])  # placeholder for current block's code byte
    code_pos = 0
    for b in data:
        if b == 0:
            out[code_pos] = len(out) - code_pos
            code_pos = len(out)
            out.append(0)  # new block placeholder
        else:
            out.append(b)
            # A block holds at most 0xFE data bytes (code 0xFF).
            if len(out) - code_pos == 0xFF:
                out[code_pos] = 0xFF
                code_pos = len(out)
                out.append(0)
    out[code_pos] = len(out) - code_pos
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    out = bytearray()
    pos = 0
    n = len(data)
    while pos < n:
        code = data[pos]
        if code == 0:
            raise ValueError("zero byte inside COBS data")
        if pos + code > n:
            raise ValueError("code byte points past end of data")
        out += data[pos + 1: pos + code]
        pos += code
        # A full block (code 0xFF) is a continuation with no zero byte
        # implied; otherwise a following block means a zero byte was in the data.
        if code != 0xFF and pos < n:
            out.append(0)
    return bytes(out)
