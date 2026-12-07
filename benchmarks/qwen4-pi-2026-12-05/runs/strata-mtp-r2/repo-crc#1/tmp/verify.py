def ccitt_false(data, crc=0xFFFF):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc

def xmodem(data, crc=0x0000):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc

def kermit(data, crc=0x0000):
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc >> 1) ^ 0x8408) if crc & 1 else (crc >> 1)
    return crc & 0xFFFF

msg = b'123456789'
print("ccitt_false:", hex(ccitt_false(msg)), "want 0x29b1")
print("xmodem:", hex(xmodem(msg)), "want 0x31c3")
print("kermit:", hex(kermit(msg)), "want 0x2189")

# chaining checks
import os, random
random.seed(1)
def chain(fn, init):
    for _ in range(200):
        a = bytes(random.getrandbits(8) for _ in range(random.randint(0, 40)))
        b = bytes(random.getrandbits(8) for _ in range(random.randint(0, 40)))
        if fn(a + b) != fn(b, fn(a, init)):
            return False, (a, b)
    return True, None

print("chain ccitt:", chain(ccitt_false, 0xFFFF))
print("chain xmodem:", chain(xmodem, 0))
print("chain kermit:", chain(kermit, 0))
