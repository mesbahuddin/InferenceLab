"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self._count = 0    # number of bytes stored

    def __len__(self):
        return self._count

    def free(self):
        return self.capacity - self._count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        if n == 0:
            return 0
        first = min(n, self.capacity - self.head)
        self.buf[self.head:self.head + first] = data[:first]
        if n > first:
            self.buf[:n - first] = data[first:n]
        self.head = (self.head + n) % self.capacity
        self._count += n
        return n

    def _read(self, n: int) -> bytes:
        n = min(n, self._count)
        if n == 0:
            return b""
        first = min(n, self.capacity - self.tail)
        if n <= first:
            return bytes(self.buf[self.tail:self.tail + n])
        return bytes(self.buf[self.tail:]) + bytes(self.buf[:n - first])

    def get(self, n: int) -> bytes:
        out = self._read(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self._count -= len(out)
        return out

    def peek(self, n: int) -> bytes:
        return self._read(n)