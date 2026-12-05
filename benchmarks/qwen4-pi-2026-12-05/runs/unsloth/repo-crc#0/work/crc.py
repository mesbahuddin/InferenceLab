"""CRC-16 routines used by the bootloader protocol."""


def _crc16_msb(data: bytes, crc: int, poly: int) -> int:
    """Process data MSB-first with the given polynomial."""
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
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, xorout 0.

    Check value for b'123456789' is 0x29B1. Chainable:
    crc16_ccitt_false(b, crc16_ccitt_false(a)) == crc16_ccitt_false(a + b).
    """
    return _crc16_msb(data, crc, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0.

    Check value for b'123456789' is 0x31C3. Chainable.
    """
    return _crc16_msb(data, crc, 0x1021)


def _crc16_lsb(data: bytes, crc: int, poly_reflected: int) -> int:
    """Process data LSB-first with the given reflected polynomial."""
    crc &= 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ poly_reflected
            else:
                crc >>= 1
    return crc & 0xFFFF


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: reflected, poly 0x1021 reflected = 0x8408, init 0, xorout 0.

    Check value for b'123456789' is 0x2189. Chainable.
    """
    return _crc16_lsb(data, crc, 0x8408)