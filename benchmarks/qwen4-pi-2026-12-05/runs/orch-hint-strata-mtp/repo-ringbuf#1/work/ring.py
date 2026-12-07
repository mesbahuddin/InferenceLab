"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self.count = 0     # number of stored bytes

    def __len__(self):
        return self.count

    def free(self):
        return self.capacity - self.count

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        end = self.head + n
        if end <= self.capacity:
            self.buf[self.head:end] = data[:n]
        else:
            first = self.capacity - self.head
            self.buf[self.head:] = data[:first]
            self.buf[: n - first] = data[first:n]
        self.head = end % self.capacity
        self.count += n
        return n

    def get(self, n: int) -> bytes:
        n = min(n, self.count)
        out = self._slice(self.tail, n)
        self.tail = (self.tail + n) % self.capacity if self.capacity else 0
        self.count -= n
        return out

    def peek(self, n: int) -> bytes:
        return self._slice(self.tail, min(n, self.count))

    def _slice(self, start: int, n: int) -> bytes:
        end = start + n
        if end <= self.capacity:
            return bytes(self.buf[start:end])
        return bytes(self.buf[start:]) + bytes(self.buf[: end - self.capacity])