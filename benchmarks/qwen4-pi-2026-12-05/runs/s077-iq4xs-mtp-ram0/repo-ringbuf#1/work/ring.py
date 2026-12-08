"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self.count = 0     # number of bytes stored

    def __len__(self):
        return self.count

    def free(self):
        return self.capacity - self.count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        first = min(n, self.capacity - self.head)
        self.buf[self.head:self.head + first] = data[:first]
        if n > first:
            self.buf[:n - first] = data[first:n]
        self.head = (self.head + n) % self.capacity
        self.count += n
        return n

    def get(self, n: int) -> bytes:
        return self._read(n, consume=True)

    def peek(self, n: int) -> bytes:
        return self._read(n, consume=False)

    def _read(self, n: int, consume: bool) -> bytes:
        n = min(n, self.count)
        first = min(n, self.capacity - self.tail)
        out = bytes(self.buf[self.tail:self.tail + first])
        if n > first:
            out += bytes(self.buf[:n - first])
        if consume:
            self.tail = (self.tail + n) % self.capacity
            self.count -= n
        return out