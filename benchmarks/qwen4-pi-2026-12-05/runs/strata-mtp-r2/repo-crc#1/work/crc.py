"""CRC-16 routines used by the bootloader protocol.

All functions share the chainable signature ``(data, crc=<init>) -> int`` and
always return a 16-bit unsigned int.  They are chainable in the sense that

    fn(b, fn(a)) == fn(a + b)

for every ``fn`` here (with the appropriate ``crc`` argument).
"""


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE.

    poly 0x1021, init 0xFFFF, no reflection, xorout 0.  The check value for
    ``b'123456789'`` is ``0x29B1``.  Chainable.
    """
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return crc & 0xFFFF


def crc16_xmodem(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/XMODEM.

    poly 0x1021, init 0x0000, no reflection, xorout 0.  The check value for
    ``b'123456789'`` is ``0x31C3``.  Chainable.
    """
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return crc & 0xFFFF


def crc16_kermit(data: bytes, crc: int = 0x0000) -> int:
    """CRC-16/KERMIT.

    Reflected: reflected poly 0x8408 (0x1021 reflected), init 0x0000, xorout 0.
    The check value for ``b'123456789'`` is ``0x2189``.  Chainable.
    """
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & 0xFFFF