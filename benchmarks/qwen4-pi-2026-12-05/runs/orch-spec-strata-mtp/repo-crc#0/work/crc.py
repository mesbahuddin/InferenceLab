"""CRC-16 routines used by the bootloader protocol."""

MASK16 = 0xFFFF


def _to_bytes(data) -> bytes:
    """Accept bytes, bytearray, memoryview (or any buffer) as bytes."""
    if isinstance(data, bytes):
        return data
    if isinstance(data, (bytearray, memoryview)):
        return bytes(data)
    try:
        return bytes(data)
    except TypeError as exc:  # pragma: no cover - defensive
        raise TypeError(f"unsupported data type: {type(data).__name__}") from exc


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, not reflected, xorout 0."""
    crc = crc & MASK16
    for byte in _to_bytes(data):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & MASK16
            else:
                crc = (crc << 1) & MASK16
    return crc


def crc16_xmodem(data: bytes, crc: int = 0) -> int:
    """CRC-16/XMODEM: poly 0x1021, init 0x0000, not reflected, xorout 0."""
    crc = crc & MASK16
    for byte in _to_bytes(data):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & MASK16
            else:
                crc = (crc << 1) & MASK16
    return crc


def crc16_kermit(data: bytes, crc: int = 0) -> int:
    """CRC-16/KERMIT: reflected algorithm, poly 0x8408, init 0, xorout 0.

    The plain (unswapped) register value is returned.
    """
    crc = crc & MASK16
    for byte in _to_bytes(data):
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & MASK16
