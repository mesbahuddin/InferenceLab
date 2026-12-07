"""CRC-16 routines used by the bootloader protocol.

All functions share the chainable signature (data: bytes, crc: int) -> int:
feeding the previous result back in continues the CRC, i.e.

    f(b, f(a)) == f(a + b)

Results are always 16-bit unsigned ints.
"""


def _crc16_msb(data: bytes, crc: int, poly: int) -> int:
    """Shared MSB-first (non-reflected) CRC-16 core."""
    crc &= 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, xorout 0."""
    return _crc16_msb(data, crc, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0."""
    return _crc16_msb(data, crc, 0x1021)


def crc16_kermit(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/KERMIT: reflected, poly 0x8408 (reflected 0x1021), init 0."""
    crc &= 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & 0xFFFF