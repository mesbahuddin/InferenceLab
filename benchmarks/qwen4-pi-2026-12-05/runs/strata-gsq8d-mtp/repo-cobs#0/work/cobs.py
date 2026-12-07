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
            if len(block) == 254:  # max run: code 0xFF means "no zero terminator"
                out.append(255)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError for malformed input: a zero byte inside the data,
    or a code byte that points past the end of the frame.
    """
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError("zero byte inside COBS data")
        end = i + code  # code byte + (code - 1) data bytes
        if end > n:
            raise ValueError("code byte points past end of data")
        out += data[i + 1:end]
        i = end
        if i < n and code != 255:
            out.append(0)  # zero terminator implied by code < 0xFF
    return bytes(out)
