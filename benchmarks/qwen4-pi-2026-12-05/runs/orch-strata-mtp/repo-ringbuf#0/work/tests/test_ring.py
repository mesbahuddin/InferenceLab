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
        self.assertEqual(r.put(b"01234567"), 8)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.free(), 0)
        # buffer is full: further put returns 0 and doesn't overwrite
        self.assertEqual(r.put(b"xy"), 0)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"01234567")
        self.assertEqual(len(r), 0)

    def test_get_all_in_order_when_full(self):
        r = RingBuffer(5)
        r.put(b"hello")
        self.assertEqual(r.get(5), b"hello")

    def test_wrap_around_read(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"123456"), 6)   # slots 0-5
        self.assertEqual(r.get(4), b"1234")     # tail -> 4
        self.assertEqual(r.put(b"abcdef"), 6)   # wraps: slots 4,5,6,7,0,1
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"56abcdef")

    def test_partial_put_not_enough_space(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(r.get(3), b"abc")
        self.assertEqual(r.put(b"wxyz"), 3)     # only 3 bytes free
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"d" + b"wxy")  # 'd' from before the wrap

    def test_peek_matches_get_and_preserves_state(self):
        r = RingBuffer(8)
        r.put(b"abcdef")
        before = (r.head, r.tail, r.count)
        p = r.peek(4)
        self.assertEqual(p, b"abcd")
        self.assertEqual((r.head, r.tail, r.count), before)
        self.assertEqual(len(r), 6)
        self.assertEqual(r.get(4), p)
        self.assertEqual(len(r), 2)

    def test_peek_across_wrap(self):
        r = RingBuffer(8)
        r.put(b"123456")
        r.get(6)                  # tail -> 6
        r.put(b"abcdef")          # wraps into slots 6,7,0,1
        self.assertEqual(r.peek(8), b"abcdef")
        self.assertEqual(len(r), 6)
        self.assertEqual(r.get(8), b"abcdef")

    def test_get_and_peek_zero(self):
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.get(0), b"")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.get(-1), b"")
        self.assertEqual(len(r), 3)

    def test_get_more_than_available(self):
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.get(10), b"abc")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(2), b"")

    def test_random_vs_reference(self):
        rng = random.Random(1234)
        cap = 8
        r = RingBuffer(cap)
        ref = bytearray()  # FIFO reference model
        for step in range(5000):
            op = rng.random()
            if op < 0.4:
                data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, cap + 2)))
                expected_written = min(len(data), cap - len(ref))
                written = r.put(data)
                self.assertEqual(written, expected_written)
                ref += data[:written]
            elif op < 0.7:
                n = rng.randrange(0, cap + 2)
                got = r.get(n)
                expected = bytes(ref[:n])
                self.assertEqual(got, expected)
                del ref[:n]
            else:
                n = rng.randrange(0, cap + 2)
                p = r.peek(n)
                self.assertEqual(p, bytes(ref[:n]))
            self.assertEqual(len(r), len(ref))
            self.assertEqual(r.free(), cap - len(ref))


if __name__ == "__main__":
    unittest.main()