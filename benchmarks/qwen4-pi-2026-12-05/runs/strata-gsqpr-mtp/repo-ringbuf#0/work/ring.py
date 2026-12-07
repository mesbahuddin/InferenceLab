"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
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
        self.head = (self.head + n) % self.capacity
        self.count += n
        return n

    def _read_bytes(self, tail: int, n: int) -> bytes:
        """Read up to n bytes starting at position *tail*, handling wrap."""
        first_chunk = self.capacity - tail          # bytes from tail to end of storage
        if n <= first_chunk:
            return bytes(self.buf[tail:tail + n])
        return bytes(self.buf[tail:]) + bytes(self.buf[:n - first_chunk])

    def get(self, n: int) -> bytes:
        n = min(n, self.count)
        out = self._read_bytes(self.tail, n)
        self.tail = (self.tail + n) % self.capacity
        self.count -= n
        return out

    def peek(self, n: int) -> bytes:
        """Return up to n bytes that get(n) would return, without consuming."""
        n = min(n, self.count)
        return self._read_bytes(self.tail, n)
