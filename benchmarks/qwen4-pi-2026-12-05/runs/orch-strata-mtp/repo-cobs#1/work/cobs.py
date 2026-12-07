"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    out.append(0)  # placeholder code byte for the first block
    code_pos = 0
    code = 1
    n = len(data)
    for idx in range(n):
        b = data[idx]
        if b == 0:
            out[code_pos] = code
            code_pos = len(out)
            out.append(0)  # placeholder for the new (empty) block
            code = 1
        else:
            out.append(b)
            code += 1
            if code == 0xFF:
                # Current block now holds 254 data bytes. Emit it eagerly
                # with code 0xFF only if more input remains; otherwise leave
                # it as the final block so no extra 0x01 block is appended
                # after a trailing full 0xFF block.
                if idx < n - 1:
                    out[code_pos] = 0xFF
                    code_pos = len(out)
                    out.append(0)  # placeholder for the new block
                    code = 1
    out[code_pos] = code
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    if not data:
        raise ValueError("empty frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        c = data[i]
        i += 1
        if c == 0:
            raise ValueError("zero code byte")
        if i + c - 1 > n:
            raise ValueError("code points past end of data")
        block = data[i:i + c - 1]
        if 0 in block:
            raise ValueError("zero byte in data segment")
        out += block
        i += c - 1
        if c < 0xFF and i < n:
            out.append(0)
    return bytes(out)