import random
import unittest
from collections import deque

from ring import RingBuffer


class ReferenceModel:
    """Simple FIFO reference using a bytes accumulator."""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = bytearray()

    def put(self, data: bytes) -> int:
        room = self.capacity - len(self.data)
        n = min(len(data), room)
        self.data += data[:n]
        return n

    def get(self, n: int) -> bytes:
        n = min(n, len(self.data))
        out = bytes(self.data[:n])
        del self.data[:n]
        return out

    def peek(self, n: int) -> bytes:
        n = min(n, len(self.data))
        return bytes(self.data[:n])


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_fill_to_capacity(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"01234567"), 8)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.free(), 0)
        # Full buffer must not accept more data, and must not look empty.
        self.assertEqual(r.put(b"xyz"), 0)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"01234567")
        self.assertEqual(len(r), 0)

    def test_put_partial_fit(self):
        r = RingBuffer(5)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(r.put(b"defgh"), 2)  # only 2 bytes fit
        self.assertEqual(r.put(b"ij"), 0)
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"abcde")

    def test_get_across_wrap(self):
        r = RingBuffer(8)
        r.put(b"abcdef")          # indices 0..5
        self.assertEqual(r.get(4), b"abcd")   # tail = 4, remaining "ef"
        r.put(b"12345")           # wraps: indices 6,7,0,1,2 -> head = 3
        self.assertEqual(len(r), 7)
        self.assertEqual(r.get(6), b"ef1234")
        self.assertEqual(len(r), 1)
        self.assertEqual(r.get(3), b"5")
        self.assertEqual(len(r), 0)

    def test_peek_matches_get(self):
        r = RingBuffer(6)
        r.put(b"hello")
        p = r.peek(4)
        self.assertEqual(p, b"hell")
        self.assertEqual(len(r), 5)      # peek does not consume
        self.assertEqual(r.free(), 1)
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(len(r.get(4)), 4)
        self.assertEqual(r.get(1), b"o")

    def test_peek_across_wrap(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(2), b"ab")   # tail = 2, remaining "cd"
        r.put(b"ef")                        # wraps: indices 2,3 -> head = 0
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(4), b"cdef")
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(len(r), 0)

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(0), b"")
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(len(r), 0)

    def test_capacity_one(self):
        r = RingBuffer(1)
        self.assertEqual(r.put(b"ab"), 1)
        self.assertEqual(r.put(b"c"), 0)
        self.assertEqual(len(r), 1)
        self.assertEqual(r.peek(1), b"a")
        self.assertEqual(r.get(2), b"a")
        self.assertEqual(r.put(b"cd"), 1)
        self.assertEqual(r.get(1), b"c")

    def test_interleaved_vs_reference(self):
        rng = random.Random(1234)
        for capacity in (1, 2, 3, 7, 16):
            r = RingBuffer(capacity)
            ref = ReferenceModel(capacity)
            for _ in range(500):
                if rng.random() < 0.5:
                    data = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, capacity + 2)))
                    self.assertEqual(r.put(data), ref.put(data),
                                     f"put mismatch (cap={capacity})")
                else:
                    n = rng.randint(0, capacity + 1)
                    self.assertEqual(r.get(n), ref.get(n),
                                     f"get mismatch (cap={capacity})")
                # keep states consistent
                self.assertEqual(len(r), len(ref.data))
                self.assertEqual(r.free(), capacity - len(ref.data))
                self.assertEqual(r.peek(capacity + 1), ref.peek(capacity))


if __name__ == "__main__":
    unittest.main()
