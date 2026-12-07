"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self._count = 0    # number of unread bytes

    def __len__(self):
        return self._count

    def free(self):
        return self.capacity - self._count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        first = min(n, self.capacity - self.head)
        self.buf[self.head:self.head + first] = data[:first]
        if n > first:
            self.buf[:n - first] = data[first:n]
        self.head = (self.head + n) % self.capacity
        self._count += n
        return n

    def get(self, n: int) -> bytes:
        n = min(n, self._count)
        out = self._slice(self.tail, n)
        self.tail = (self.tail + n) % self.capacity
        self._count -= n
        return out

    def peek(self, n: int) -> bytes:
        n = min(n, self._count)
        return self._slice(self.tail, n)

    def _slice(self, start: int, n: int) -> bytes:
        """Return up to n bytes starting at index start, wrapping if needed."""
        first = min(n, self.capacity - start)
        chunk = bytes(self.buf[start:start + first])
        if n > first:
            chunk += bytes(self.buf[:n - first])
        return chunk
