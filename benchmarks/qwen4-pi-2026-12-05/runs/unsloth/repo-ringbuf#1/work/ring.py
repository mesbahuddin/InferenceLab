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

    def peek(self, n: int) -> bytes:
        """Return up to n bytes that get(n) would return, without consuming."""
        n = min(n, self.count)
        end = self.tail + n
        if end <= self.capacity:
            return bytes(self.buf[self.tail:end])
        return bytes(self.buf[self.tail:]) + bytes(self.buf[:end - self.capacity])

    def get(self, n: int) -> bytes:
        n = min(n, self.count)
        end = self.tail + n
        if end <= self.capacity:
            out = bytes(self.buf[self.tail:end])
        else:
            out = bytes(self.buf[self.tail:]) + bytes(self.buf[:end - self.capacity])
        self.tail = end % self.capacity
        self.count -= n
        return out