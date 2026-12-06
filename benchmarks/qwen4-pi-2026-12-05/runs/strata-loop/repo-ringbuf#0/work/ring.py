"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self.count = 0     # bytes currently stored

    def __len__(self):
        return self.count

    def free(self):
        return self.capacity - self.count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        self.head = (self.head + n) % self.capacity
        self.count += n
        return n

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self.count -= len(out)
        return out

    def peek(self, n: int) -> bytes:
        n = min(n, self.count)
        if n <= self.capacity - self.tail:
            return bytes(self.buf[self.tail:self.tail + n])
        first = self.buf[self.tail:]
        return bytes(first) + bytes(self.buf[:n - len(first)])