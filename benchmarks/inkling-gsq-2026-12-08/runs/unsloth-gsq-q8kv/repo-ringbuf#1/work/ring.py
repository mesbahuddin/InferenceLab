"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self.count = 0     # number of bytes currently stored

    def __len__(self):
        return self.count

    def free(self):
        return self.capacity - self.count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        if n:
            self.head = (self.head + n) % self.capacity
        self.count += n
        return n

    def get(self, n: int) -> bytes:
        n = min(n, self.count)
        out = bytes(self.buf[(self.tail + i) % self.capacity] for i in range(n))
        if n:
            self.tail = (self.tail + n) % self.capacity
        self.count -= n
        return out

    def peek(self, n: int) -> bytes:
        n = min(n, self.count)
        return bytes(self.buf[(self.tail + i) % self.capacity] for i in range(n))
