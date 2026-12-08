"""CRC-16 routines used by the bootloader protocol.

All functions are chainable: crc16_*(a + b, crc16_*(a)) == crc16_*(a + b).
Results are 16-bit unsigned ints.
"""


def _crc16_ccitt_false(data: bytes, crc: int, reflected: bool) -> int:
    """Shared core for CCITT-family CRC-16 variants (poly 0x1021)."""
    crc &= 0xFFFF
    if not reflected:
        for b in data:
            crc ^= b << 8
            for _ in range(8):
                if crc & 0x8000:
                    crc = ((crc << 1) ^ 0x1021) & 0xFFFF
                else:
                    crc = (crc << 1) & 0xFFFF
        return crc
    # Reflected form (Kermit): poly 0x1021 reflected = 0x8408, LSB-first.
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, xorout 0.

    Check value for b'123456789' is 0x29B1.
    """
    return _crc16_ccitt_false(data, crc, reflected=False)


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, no reflection, xorout 0.

    Check value for b'123456789' is 0x31C3.
    """
    return _crc16_ccitt_false(data, crc, reflected=False)


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: poly 0x1021 (reflected 0x8408), init 0x0000, reflected.

    Check value for b'123456789' is 0x2189.
    """
    return _crc16_ccitt_false(data, crc, reflected=True)