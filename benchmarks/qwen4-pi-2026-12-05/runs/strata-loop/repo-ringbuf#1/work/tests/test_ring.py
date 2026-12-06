import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_reports_full_not_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_put_partial_when_full(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(len(r), 4)
        # no overwrite: original data intact
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_read(self):
        r = RingBuffer(4)
        r.put(b"ab")
        r.get(2)
        r.put(b"cdef")  # wraps around storage
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(3), b"cde")
        self.assertEqual(r.get(10), b"f")

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(r.peek(10), b"abcd")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(2), b"ab")

    def test_peek_wraps(self):
        r = RingBuffer(4)
        r.put(b"ab")
        r.get(2)
        r.put(b"cdef")
        self.assertEqual(r.peek(3), b"cde")
        self.assertEqual(len(r), 4)


if __name__ == "__main__":
    unittest.main()