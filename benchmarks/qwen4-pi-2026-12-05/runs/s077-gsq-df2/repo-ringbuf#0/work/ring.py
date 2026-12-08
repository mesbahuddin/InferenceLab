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
        end = self.head + n
        if end <= self.capacity:
            self.buf[self.head:end] = data[:n]
        else:
            first = min(self.capacity - self.head, n)
            self.buf[self.head:] = data[:first]
            self.buf[:n - first] = data[first:n]
        self.head = end % self.capacity
        self.count += n
        return n

    def peek(self, n: int) -> bytes:
        n = min(n, self.count)
        end = self.tail + n
        if end <= self.capacity:
            return bytes(self.buf[self.tail:end])
        return bytes(self.buf[self.tail:] + self.buf[:end - self.capacity])

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self.count -= len(out)
        return out