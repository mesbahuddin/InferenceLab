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
        first = min(n, self.capacity - self.head)
        self.buf[self.head:self.head + first] = data[:first]
        rest = n - first
        if rest:
            self.buf[:rest] = data[first:n]
        self.head = (self.head + n) % self.capacity
        self.count += n
        return n

    def peek(self, n: int) -> bytes:
        n = min(n, self.count)
        first = min(n, self.capacity - self.tail)
        out = bytes(self.buf[self.tail:self.tail + first])
        if n > first:
            out += bytes(self.buf[:n - first])
        return out

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self.count -= len(out)
        return out