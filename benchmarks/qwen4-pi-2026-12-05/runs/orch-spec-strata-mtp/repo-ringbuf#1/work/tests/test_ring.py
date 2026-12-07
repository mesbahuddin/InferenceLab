import random
import unittest
from collections import deque

from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_fill_to_capacity(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abcdefgh"), 8)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.free(), 0)
        # full buffer: put returns 0 and preserves contents
        self.assertEqual(r.put(b"xy"), 0)
        self.assertEqual(r.get(8), b"abcdefgh")

    def test_wraparound_get(self):
        # 8 bytes capacity: write 7, read 5, write 3 -> data spans the wrap
        r = RingBuffer(8)
        r.put(b"abcdefg")
        r.get(5)              # left: "fg" at indices 5,6
        r.put(b"xyz")         # x@7, y@0, z@1 -> unread: f g x y z
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"fgxyz")
        self.assertEqual(r.get(1), b"")

    def test_peek_not_consuming(self):
        r = RingBuffer(8)
        r.put(b"abcdefg")
        r.get(5)              # left: "fg" at 5,6
        r.put(b"hi")          # h@7, i@0 -> unread: f g h i
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(10), b"fghi")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(4), b"fghi")
        self.assertEqual(len(r), 0)

    def test_peek_wraparound_matches_get(self):
        r = RingBuffer(8)
        r.put(b"1234567")
        r.get(5)              # left: "67"
        r.put(b"ABC")         # A@7, B@0, C@1 -> unread: 6 7 A B C
        self.assertEqual(r.peek(5), b"67ABC")
        self.assertEqual(r.peek(5), r.get(5))

    def test_partial_put(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.put(b"cd"), 2)      # free space used
        self.assertEqual(r.put(b"efgh"), 0)    # buffer full again
        self.assertEqual(r.get(4), b"cdcd")
        self.assertEqual(r.put(b"efgh"), 4)    # only 4 fit
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"efgh")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")

    def test_nonpositive_n(self):
        r = RingBuffer(4)
        r.put(b"ab")
        self.assertEqual(r.get(0), b"")
        self.assertEqual(r.get(-1), b"")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.peek(-5), b"")
        self.assertEqual(len(r), 2)

    def test_randomized_against_reference(self):
        rng = random.Random(1234)
        for capacity in (1, 2, 3, 5, 8, 16, 17):
            r = RingBuffer(capacity)
            ref = deque()  # FIFO of ints
            for step in range(3000):
                op = rng.choice(["put", "get", "peek", "len", "free"])
                if op == "put":
                    data = bytes(rng.randrange(256) for _ in range(rng.randrange(capacity + 2)))
                    expected = min(len(data), capacity - len(ref))
                    self.assertEqual(r.put(data), expected, f"cap={capacity} step={step}")
                    ref.extend(data[:expected])
                elif op == "get":
                    n = rng.randrange(0, capacity + 2)
                    take = min(n, len(ref))
                    expected = bytes(ref.popleft() for _ in range(take))
                    self.assertEqual(r.get(n), expected, f"cap={capacity} step={step}")
                elif op == "peek":
                    n = rng.randrange(0, capacity + 2)
                    take = min(n, len(ref))
                    expected = bytes(ref[i] for i in range(take))
                    self.assertEqual(r.peek(n), expected, f"cap={capacity} step={step}")
                elif op == "len":
                    self.assertEqual(len(r), len(ref))
                else:
                    self.assertEqual(r.free(), capacity - len(ref))


if __name__ == "__main__":
    unittest.main()