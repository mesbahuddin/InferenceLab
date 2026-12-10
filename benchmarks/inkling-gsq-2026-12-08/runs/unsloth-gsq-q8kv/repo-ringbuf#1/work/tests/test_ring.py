import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")


if __name__ == "__main__":
    unittest.main()

class TestRingBufferFixes(unittest.TestCase):
    def test_full_reports_len(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"e"), 0)  # never overwrites unread data
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_around_read(self):
        r = RingBuffer(5)
        r.put(b"abc")
        r.get(2)            # tail=2
        r.put(b"de")       # head wraps: 3,4 -> head=0? head=3, put 2 -> head=0... positions 3,4
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(3), b"cde")

    def test_peek_does_not_consume(self):
        r = RingBuffer(6)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.peek(99), b"hello")
        self.assertEqual(r.get(4), b"hell")
        self.assertEqual(r.peek(10), b"o")
        self.assertEqual(len(r), 1)

    def test_zero_capacity(self):
        r = RingBuffer(0)
        self.assertEqual(r.put(b"x"), 0)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(1), b"")
        self.assertEqual(r.peek(1), b"")

    def test_get_over_capacity_and_partial_put(self):
        r = RingBuffer(3)
        self.assertEqual(r.put(b"abcdef"), 3)
        self.assertEqual(r.get(10), b"abc")
