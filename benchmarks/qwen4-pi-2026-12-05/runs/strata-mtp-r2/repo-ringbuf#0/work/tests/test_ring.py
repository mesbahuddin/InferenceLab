import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_reports_capacity_not_empty(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)

    def test_put_never_overwrites_unread(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"ef"), 2)

    def test_wrap_around_read(self):
        r = RingBuffer(8)
        r.put(b"abc")
        r.get(2)
        r.put(b"defgh")
        self.assertEqual(len(r), 6)
        # reads wrap past end of storage
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(r.get(10), b"gh")

    def test_free_allows_fill_after_wrap(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        r.get(3)
        self.assertEqual(r.put(b"xyz"), 3)
        self.assertEqual(r.get(4), b"dxyz")

    def test_peek_does_not_consume(self):
        r = RingBuffer(8)
        r.put(b"abcde")
        r.get(3)
        r.put(b"fgh")
        self.assertEqual(len(r), 5)
        # peek wraps past end of storage
        self.assertEqual(r.peek(5), b"defgh")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"defgh")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.peek(2), b"")


if __name__ == "__main__":
    unittest.main()
