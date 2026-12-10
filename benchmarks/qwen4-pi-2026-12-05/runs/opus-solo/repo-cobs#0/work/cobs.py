"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    n = len(data)
    for i, b in enumerate(data):
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
            if len(block) == 254:
                # Maximum-length group: code 0xFF, no implied zero.
                out.append(0xFF)
                out += block
                block.clear()
                if i == n - 1:
                    # Data ended exactly on a full group; no final group needed.
                    return bytes(out)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError if the frame contains a zero byte or a code byte
    points past the end of the frame.
    """
    data = bytes(data)
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        code = data[i]
        if code == 0:
            raise ValueError(f"zero byte in COBS data at offset {i}")
        end = i + code
        if end > n:
            raise ValueError(
                f"COBS code byte at offset {i} points past end of frame"
            )
        block = data[i + 1:end]
        if 0 in block:
            raise ValueError(
                f"zero byte in COBS data at offset {i + 1 + block.index(0)}"
            )
        out += block
        i = end
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)
