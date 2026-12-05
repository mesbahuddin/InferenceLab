"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    i = 0
    n = len(data)
    while True:
        # Emit one code byte followed by a run of up to 254 non-zero bytes.
        start = i
        count = 0
        while i < n and data[i] != 0 and count < 254:
            i += 1
            count += 1
        out.append(count + 1)
        out += data[start:i]
        if i >= n:
            break
        if count == 254:
            # Code byte 0xFF: no implicit zero after this segment; the run
            # simply continues in the next code byte / segment.
            continue
        # data[i] == 0: the zero is encoded implicitly by the next code byte.
        i += 1
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError on malformed input: a zero byte inside the frame, or a
    code byte that points past the end of the frame.
    """
    n = len(data)
    if n == 0:
        raise ValueError("empty frame")
    out = bytearray()
    pos = 0
    while pos < n:
        code = data[pos]
        if code == 0:
            raise ValueError("zero byte inside COBS frame")
        if code == 0xFF:
            # Segment is exactly 254 bytes, no implicit zero follows.
            if n - pos - 1 < 254:
                raise ValueError("code byte points past the end of the frame")
            out += data[pos + 1 : pos + 255]
            pos += 255
        else:
            # code - 1 data bytes, then (unless frame ends here) an implicit
            # zero byte before the next code byte.
            if pos + code > n:
                raise ValueError("code byte points past the end of the frame")
            out += data[pos + 1 : pos + code]
            if pos + code < n:
                out.append(0)
            pos += code
    return bytes(out)