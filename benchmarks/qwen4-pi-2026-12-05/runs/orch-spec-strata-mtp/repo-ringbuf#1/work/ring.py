"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self._count = 0    # number of unread bytes

    def __len__(self):
        return self._count

    def free(self):
        return self.capacity - len(self)

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        self.head = (self.head + n) % self.capacity
        self._count += n
        return n

    def _read(self, n: int) -> bytes:
        """Return the next n unread bytes without consuming them."""
        n = max(0, min(n, len(self)))
        first = min(n, self.capacity - self.tail)
        return bytes(self.buf[self.tail:self.tail + first]) + \
            bytes(self.buf[0:n - first])

    def get(self, n: int) -> bytes:
        out = self._read(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self._count -= len(out)
        return out

    def peek(self, n: int) -> bytes:
        return self._read(n)