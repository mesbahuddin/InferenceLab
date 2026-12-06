import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_reports_not_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_partial_when_full(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)  # writes only what fits
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"ef"), 2)

    def test_put_never_overwrites_unread(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"xyz"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_around_get(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)               # tail now at 2
        self.assertEqual(r.put(b"de"), 2)  # wraps: buf = d e c ...
        self.assertEqual(r.put(b"f"), 1)   # buf = d e c f, full
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(3), b"cde")  # read wraps past end
        self.assertEqual(r.get(5), b"f")    # only one byte left
        self.assertEqual(len(r), 0)

    def test_peek(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 4)          # not consumed
        self.assertEqual(r.peek(10), b"abcd")
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.peek(2), b"cd")

    def test_peek_wrap_around(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)            # tail=2
        r.put(b"de")        # buf = [e,b,c,d], tail=2, count=3 -> logical: c d e
        self.assertEqual(r.peek(3), b"cde")   # wraps past end
        self.assertEqual(r.peek(3), b"cde")   # still unconsumed
        self.assertEqual(r.get(3), b"cde")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.peek(3), b"")


if __name__ == "__main__":
    unittest.main()