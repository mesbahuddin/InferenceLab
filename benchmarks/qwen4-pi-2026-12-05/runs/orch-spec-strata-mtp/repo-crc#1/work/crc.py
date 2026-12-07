"""CRC-16 routines used by the bootloader protocol."""


def _crc16_msb(data, crc: int, poly: int) -> int:
    """Non-reflected CRC over data (bytes, bytearray, memoryview)."""
    crc &= 0xFFFF
    for b in bytes(data):
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, not reflected, xorout 0."""
    return _crc16_msb(data, crc, 0x1021)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, not reflected, xorout 0."""
    return _crc16_msb(data, crc, 0x1021)


def _crc16_reflected(data, crc: int) -> int:
    """Reflected CRC-16 with reflected poly 0x8408 (reverse of 0x1021)."""
    crc &= 0xFFFF
    for b in bytes(data):
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & 0xFFFF


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: poly 0x1021 reflected (0x8408), init 0x0000,
    reflected in/out, xorout 0."""
    return _crc16_reflected(data, crc)