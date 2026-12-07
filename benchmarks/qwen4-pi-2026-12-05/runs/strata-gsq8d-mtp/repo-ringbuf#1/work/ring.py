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

    def peek(self, n: int) -> bytes:
        return self._slice(self.tail, min(n, self.count))

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self.count -= len(out)
        return out

    def _slice(self, start: int, n: int) -> bytes:
        """Return up to n bytes starting at index `start`, wrapping around."""
        end = start + n
        if end <= self.capacity:
            return bytes(self.buf[start:end])
        return bytes(self.buf[start:]) + bytes(self.buf[:end - self.capacity])