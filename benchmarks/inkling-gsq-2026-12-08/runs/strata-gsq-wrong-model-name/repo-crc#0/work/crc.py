"""CRC-16 routines used by the bootloader protocol."""


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x1021
            else:
                crc >>= 1
    return crc
