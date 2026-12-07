"""CRC-16 routines used by the bootloader protocol.

All three functions share the signature ``(data, crc=<init>) -> int`` and are
chainable::

    crc(data, crc(init)) == crc(init + data)

Results are always 16-bit unsigned ints.
"""


def _crc16_msb(data: bytes, crc: int, poly: int) -> int:
    """Non-reflected (MSB-first) table-less CRC-16."""
    crc &= 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def _crc16_lsb(data: bytes, crc: int, poly: int) -> int:
    """Reflected (LSB-first) CRC-16; ``poly`` must already be reflected."""
    crc &= 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = ((crc >> 1) ^ poly) & 0xFFFF
            else:
                crc >>= 1
    return crc


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, xorout 0.

    Check value for ``b"123456789"`` is ``0x29B1``.
    """
    return _crc16_msb(data, crc, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0.

    Check value for ``b"123456789"`` is ``0x31C3``.
    """
    return _crc16_msb(data, crc, 0x1021)


def crc16_kermit(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/KERMIT: poly 0x8408 (0x1021 reflected), init 0, refout, xorout 0.

    Check value for ``b"123456789"`` is ``0x2189``.
    """
    return _crc16_lsb(data, crc, 0x8408)