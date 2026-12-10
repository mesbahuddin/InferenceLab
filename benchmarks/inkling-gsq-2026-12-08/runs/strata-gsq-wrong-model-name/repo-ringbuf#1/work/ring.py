"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index

    def __len__(self):
        return (self.head - self.tail) % self.capacity

    def free(self):
        return self.capacity - len(self)

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        self.head = (self.head + n) % self.capacity
        return n

    def get(self, n: int) -> bytes:
        n = min(n, len(self))
        end = self.tail + n
        out = bytes(self.buf[self.tail:end])
        self.tail = end % self.capacity
        return out
