"""CRC-16 routines used by the bootloader protocol."""

MASK16 = 0xFFFF


def _crc16_msb(data, crc, poly):
    """MSB-first (non-reflected) CRC-16 update."""
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & MASK16
            else:
                crc = (crc << 1) & MASK16
    return crc & MASK16


def _crc16_lsb(data, crc, poly):
    """Reflected (LSB-first) CRC-16 update."""
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ poly
            else:
                crc >>= 1
    return crc & MASK16


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, MSB-first, xorout 0."""
    return _crc16_msb(data, crc & MASK16, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0, MSB-first, xorout 0."""
    return _crc16_msb(data, crc & MASK16, 0x1021)


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: poly 0x8408, init 0, reflected, xorout 0."""
    return _crc16_lsb(data, crc & MASK16, 0x8408)