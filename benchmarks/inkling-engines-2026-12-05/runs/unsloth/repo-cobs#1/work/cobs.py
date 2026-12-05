"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    saw_zero = False
    for b in data:
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
            saw_zero = True
        else:
            block.append(b)
            saw_zero = False
            if len(block) == 0xFE:  # block cap is 254 bytes (code 0xFF)
                out.append(0xFF)
                out += block
                block.clear()
    # Final block: always emitted (an empty final piece is required when the
    # data ends with a 0x00 byte or is empty, otherwise it just carries the
    # trailing run of non-zero bytes).
    if block or saw_zero or not data:
        out.append(len(block) + 1)
        out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    for b in data:
        if b == 0:
            raise ValueError("zero byte in COBS frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        if i + code - 1 > n:
            raise ValueError("code byte points past end of frame")
        out += data[i:i + code - 1]
        i += code - 1
        # A non-full block was terminated by a zero byte in the original
        # data; re-insert it (unless the block ended exactly at the end of
        # the frame). A full block (code == 0xFF) was split, no zero follows.
        if code != 0xFF and i < n:
            out.append(0x00)
    return bytes(out)
