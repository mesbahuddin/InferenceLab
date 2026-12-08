"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self._count = 0    # bytes currently stored

    def __len__(self):
        return self._count

    def free(self):
        return self.capacity - self._count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        self.head = (self.head + n) % self.capacity
        self._count += n
        return n

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self._count -= len(out)
        return out

    def peek(self, n: int) -> bytes:
        n = min(n, self._count)
        out = bytearray(n)
        for i in range(n):
            out[i] = self.buf[(self.tail + i) % self.capacity]
        return bytes(out)