"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index
        self.count = 0     # bytes currently stored (distinguishes full from empty)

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
        n = min(n, self.count)
        idx = self.tail
        out = bytearray()
        for _ in range(n):
            out.append(self.buf[idx])
            idx += 1
            if idx == self.capacity:
                idx = 0
        return bytes(out)

    def get(self, n: int) -> bytes:
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity
        self.count -= len(out)
        return out