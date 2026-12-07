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
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"x"), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_wraparound(self):
        r = RingBuffer(5)
        self.assertEqual(r.put(b"abcde"), 5)
        self.assertEqual(r.get(3), b"abc")
        self.assertEqual(r.put(b"XYZ"), 3)  # wraps to indices 3, 4, 0
        self.assertEqual(len(r), 5)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(5), b"deXYZ")
        self.assertEqual(r.put(b"12345"), 5)
        self.assertEqual(r.get(5), b"12345")

    def test_peek(self):
        r = RingBuffer(6)
        r.put(b"abc")
        r.get(1)
        r.put(b"defgh")  # only "de" free? free = 6-2 = 4, so "defg" fits
        # buffer now holds "bcdefg", wrapped around
        self.assertEqual(r.peek(100), b"bcdefg")
        self.assertEqual(r.peek(2), b"bc")
        self.assertEqual(len(r), 6)
        self.assertEqual(r.get(2), b"bc")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(len(r), 4)
        empty = RingBuffer(3)
        self.assertEqual(empty.peek(5), b"")

    def test_partial_puts(self):
        r = RingBuffer(6)
        self.assertEqual(r.put(b""), 0)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(r.put(b"defgh"), 3)  # only "def" fits
        self.assertEqual(len(r), 6)
        self.assertEqual(r.get(10), b"abcdef")

    def test_randomized_vs_reference(self):
        rng = random.Random(42)
        for capacity in (1, 2, 3, 7, 16):
            r = RingBuffer(capacity)
            ref = deque()
            for _ in range(2000):
                op = rng.choice(["put", "get", "peek"])
                if op == "put":
                    data = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, capacity + 3)))
                    n = r.put(data)
                    room = capacity - len(ref)
                    self.assertEqual(n, min(len(data), room))
                    ref.extend(data[:n])
                elif op == "get":
                    k = rng.randint(0, capacity + 2)
                    expect = bytes(list(ref)[:k])
                    got = r.get(k)
                    self.assertEqual(got, expect)
                    for b in got:
                        ref.popleft()
                else:
                    k = rng.randint(0, capacity + 2)
                    expect = bytes(list(ref)[:k])
                    self.assertEqual(r.peek(k), expect)
                    # peek must not consume
                    self.assertEqual(r.peek(k), expect)
                self.assertEqual(len(r), len(ref))
                self.assertEqual(r.free(), capacity - len(ref))


if __name__ == "__main__":
    unittest.main()