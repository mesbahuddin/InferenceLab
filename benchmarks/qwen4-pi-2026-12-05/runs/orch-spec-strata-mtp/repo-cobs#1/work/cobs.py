"""Consistent Overhead Byte Stuffing (COBS), per Cheshire & Baker (2001).

This module implements the standard COBS codec operating on single frames.
The 0x00 frame delimiter is *not* part of the encoded output and is not
expected by the decoder.

Encoding rules:
  * The data is split into blocks of at most 254 non-zero bytes.
  * Each block is preceded by a code byte equal to the distance to the next
    zero byte in the data (i.e. block length + 1).
  * A full 254-byte block (no zero follows before the next block boundary)
    is preceded by 0xFF and contributes no implied zero.
  * Zero bytes are removed; a code byte < 0xFF implies one 0x00 after the
    block, except for the very last block of the frame.

Decoding is the exact inverse; malformed frames raise ValueError.
"""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    i = 0
    n = len(data)
    while True:
        j = i
        # Scan forward over non-zero bytes, up to a 254-byte block limit.
        while j < n and data[j] != 0 and j - i < 254:
            j += 1
        length = j - i
        if length == 254:
            # Full block: 0xFF code, no implied zero follows.
            out.append(0xFF)
            out += data[i:j]
            i = j
            if i >= n:
                break
        else:
            # Partial (or empty) block: code = length + 1.
            out.append(length + 1)
            out += data[i:j]
            if j < n:
                # data[j] == 0: consume it; the code byte implied it.
                i = j + 1
            else:
                break
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter).

    Raises ValueError for malformed input:
      * an empty frame (a valid encoding is never empty; the empty message
        encodes to b"\\x01");
      * any 0x00 byte inside the frame;
      * a code byte whose block extends past the end of the frame.
    """
    if not data:
        raise ValueError("empty frame: a valid encoding is never empty")
    if b"\x00" in data:
        raise ValueError("0x00 byte inside frame")
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        block_len = code - 1
        if i + block_len > n:
            raise ValueError("code byte block extends past end of frame")
        out += data[i:i + block_len]
        i += block_len
        # Any code byte other than 0xFF implies a zero after the block,
        # unless the block is the last one in the frame.
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)