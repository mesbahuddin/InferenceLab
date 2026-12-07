"""Consistent Overhead Byte Stuffing (COBS).

Standard COBS as described by Cheshire & Baker ("Consistent Overhead Byte
Stuffing", Dr. Dobb's Journal) and Wikipedia. Data is split into blocks of at
most 254 non-zero bytes; each block is preceded by an overhead code byte
holding the distance (in bytes) to the next zero byte (0xFF for a full block
of 254 bytes). The trailing 0x00 frame delimiter used on the wire is NOT
included in encode()'s output and must NOT appear anywhere in the encoded
frame.
"""


def encode(data: bytes) -> bytes:
    """COBS-encode ``data``. The 0x00 frame delimiter is not appended.

    Follows standard COBS: runs of non-zero data are split into blocks of at
    most 254 bytes. A full 254-byte block is emitted as 0xFF followed by the
    254 bytes; a shorter block of k bytes is emitted as the code k+1 followed
    by the block. The output never contains a 0x00 byte.

    ``encode(b"") == b"\\x01"``.
    """
    if not data:
        return b"\x01"
    out = bytearray()
    segments = data.split(b"\x00")
    trailing_zero = data.endswith(b"\x00")
    last = len(segments) - 1
    for idx, block in enumerate(segments):
        # Split the block into full 254-byte chunks (code 0xFF), then a
        # remainder of at most 253 bytes (code len + 1).
        while len(block) >= 254:
            out.append(0xFF)
            out += block[:254]
            block = block[254:]
        if block:
            out.append(len(block) + 1)
            out += block
        elif not trailing_zero and idx == last:
            # A full 254-byte block (or empty input already handled) ending
            # the frame with no trailing zero needs no extra code byte.
            pass
        else:
            # Empty block followed by a zero delimiter (or end of a
            # zero-terminated frame): emit the zero-delimiter code 0x01.
            out.append(0x01)
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (input WITHOUT its trailing 0x00 delimiter).

    This is the exact inverse of :func:`encode`. Each code byte c means:
    copy the next c-1 bytes, then (unless this was a 0xFF full block or the
    end of the frame) an implicit 0x00 was here.

    Raises ``ValueError`` for malformed input:

    - empty input (an empty frame cannot occur: the shortest encoding is
      ``b"\\x01"``),
    - any 0x00 byte inside the frame,
    - a code byte that points past the end of the input.
    """
    if not data:
        raise ValueError("empty frame")
    if 0 in data:
        raise ValueError("zero byte inside frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        # The group's payload is data[i : i + code - 1]; position i+code-1
        # is where the next code byte (or the end of frame) must be.
        end = i + code - 1
        if end > n:
            raise ValueError(
                "code byte %d at offset %d points past end of frame" % (code, i - 1)
            )
        out += data[i:end]
        i = end
        if code != 0xFF and i < n:
            # Non-full block with more frame following: an implicit zero
            # separated this group from the next.
            out.append(0)
    return bytes(out)