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
        r = RingBuffer(5)
        self.assertEqual(r.put(b"abcde"), 5)
        self.assertEqual(len(r), 5)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"x"), 0)  # full: nothing written
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"abcde")
        self.assertEqual(len(r), 0)

    def test_put_larger_than_capacity(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdefgh"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_around(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abcdef"), 6)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"789012"), 6)  # wraps: 2 bytes left, all 6 fit
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"ef" + b"789012")  # correct FIFO order across wrap
        self.assertEqual(len(r), 0)

    def test_peek_same_as_get_and_no_state_change(self):
        r = RingBuffer(8)
        r.put(b"abcdef")
        self.assertEqual(r.peek(3), b"abc")
        self.assertEqual(len(r), 6)
        self.assertEqual(r.get(3), b"abc")
        r2 = RingBuffer(8)
        r2.put(b"abcdef")
        self.assertEqual(r2.peek(3), r2.get(3))
        self.assertEqual(r2.peek(10), r2.get(10))

    def test_peek_get_across_wrap(self):
        r = RingBuffer(8)
        r.put(b"123456")
        r.get(6)
        r.put(b"7890abcd")  # head at index 6, wraps
        self.assertEqual(r.peek(4), b"7890")
        self.assertEqual(r.peek(6), b"7890ab")
        self.assertEqual(r.get(5), b"7890a")
        self.assertEqual(r.peek(3), b"bcd")

    def test_zero_and_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.get(0), b"")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(len(r), 0)
        r.put(b"ab")
        self.assertEqual(r.get(0), b"")
        self.assertEqual(len(r), 2)

    def test_random_vs_model(self):
        for capacity in (1, 2, 3, 7, 16):
            rng = random.Random(capacity)
            r = RingBuffer(capacity)
            model = deque()
            for step in range(500):
                op = rng.choice(["put", "get", "peek", "peekget"])
                n = rng.randint(1, capacity + 2)
                if op == "put":
                    data = bytes(rng.randrange(256) for _ in range(n))
                    written = r.put(data)
                    take = min(n, capacity - len(model))
                    model.extend(data[:take])
                    self.assertEqual(written, take)
                elif op == "get":
                    got = r.get(n)
                    expected = bytes(
                        model.popleft() for _ in range(min(n, len(model)))
                    )
                    self.assertEqual(got, expected)
                elif op == "peek":
                    self.assertEqual(r.peek(n), bytes(
                        model[i] for i in range(min(n, len(model)))
                    ))
                    self.assertEqual(len(r), len(model))
                else:  # peek then get must agree
                    p = r.peek(n)
                    self.assertEqual(r.get(n), p)
                    for _ in range(len(p)):
                        model.popleft()
                self.assertEqual(len(r), len(model))
                self.assertEqual(r.free(), capacity - len(model))


if __name__ == "__main__":
    unittest.main()