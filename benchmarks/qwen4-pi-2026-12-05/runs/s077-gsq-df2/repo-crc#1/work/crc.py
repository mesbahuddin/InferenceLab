"""CRC-16 routines used by the bootloader protocol."""


def _crc16_msb(data: bytes, crc: int, poly: int) -> int:
    """Non-reflected (MSB-first) CRC-16 over `crc` starting state."""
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

    Check value for b'123456789' is 0x29B1. Chainable: passing the result
    of a previous call as `crc` continues the computation.
    """
    return _crc16_msb(data, crc, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0.

    Check value for b'123456789' is 0x31C3. Chainable.
    """
    return _crc16_msb(data, crc, 0x1021)


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: poly 0x8408 (reflected 0x1021), init 0x0000, reflected.

    Check value for b'123456789' is 0x2189. Chainable.
    """
    crc &= 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & 0xFFFF