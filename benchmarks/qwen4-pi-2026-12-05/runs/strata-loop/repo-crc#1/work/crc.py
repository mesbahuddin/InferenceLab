"""CRC-16 routines used by the bootloader protocol."""


def _crc16_msb(data: bytes, crc: int, poly: int) -> int:
    """Non-reflected CRC over data, starting from crc (MSB-first)."""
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

    Check value for b'123456789' is 0x29B1.
    """
    return _crc16_msb(data, crc & 0xFFFF, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0.

    Check value for b'123456789' is 0x31C3.
    """
    return _crc16_msb(data, crc & 0xFFFF, 0x1021)


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: reflected poly 0x8408, init 0x0000, reflected in/out.

    Check value for b'123456789' is 0x2189.
    """
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = ((crc >> 1) ^ 0x8408) & 0xFFFF
            else:
                crc >>= 1
    return crc & 0xFFFF
