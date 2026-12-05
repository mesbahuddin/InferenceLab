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

    def _read(self, n: int) -> bytes:
        out = bytearray()
        for i in range(n):
            out.append(self.buf[(self.tail + i) % self.capacity])
        return bytes(out)

    def peek(self, n: int) -> bytes:
        n = min(n, self.count)
        if n <= 0:
            return b""
        return self._read(n)

    def get(self, n: int) -> bytes:
        n = min(n, self.count)
        if n <= 0:
            return b""
        out = self._read(n)
        self.tail = (self.tail + n) % self.capacity
        self.count -= n
        return out

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[self.head] = data[i]
            self.head = (self.head + 1) % self.capacity
        self.count += n
        return n
