"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended.

    Rules (Cheshire/Baker, Wikipedia "Consistent Overhead Byte Stuffing"):
    - Each emitted group is a code byte followed by data bytes; the code
      equals the distance to the following implicit 0x00.
    - A full block of 254 bytes is emitted with code 0xFF and is NOT
      followed by an implicit zero (this is how runs > 254 bytes are split).
    - Every other code (including codes for empty blocks) is followed by an
      implicit zero in the decoded stream.
    """
    out = bytearray()
    block = bytearray()
    for b in data:
        # A full block of 254 bytes gets its own 0xFF code (no implicit
        # zero); it must be flushed before examining the next byte so a
        # following zero still produces its own code byte.
        if len(block) == 254:
            out.append(0xFF)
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

    Raises ValueError on malformed input: a zero byte anywhere in the
    input, a code byte pointing past the end of the input, or empty input.
    """
    if not data:
        raise ValueError("empty COBS frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        if code == 0:
            raise ValueError("zero byte in encoded data")
        end = i + code - 1  # exclusive end of this group's data bytes
        if end > n:
            raise ValueError("code byte points past the end of the input")
        seg = data[i:end]
        if 0 in seg:
            raise ValueError("zero byte in encoded data")
        out += seg
        # A code byte is followed by an implicit zero unless it is 0xFF
        # (full 254-byte block, no implicit zero) or the last code in the
        # frame.
        if code != 0xFF and end < n:
            out.append(0)
        i = end
    return bytes(out)