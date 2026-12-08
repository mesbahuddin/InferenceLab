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
        self.assertEqual(len(r), 0)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.put(b"cdefghij"), 2)
        self.assertEqual(r.get(2), b"cd")
        self.assertEqual(r.get(2), b"cd")
        self.assertEqual(len(r), 0)

    def test_wrap_around_read_is_complete(self):
        r = RingBuffer(8)
        r.put(b"abcde")
        self.assertEqual(r.get(3), b"abc")
        self.assertEqual(r.put(b"fgh"), 3)
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"defgh")

    def test_wrap_around_put_and_read_multiple_cycles(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(5)
        self.assertEqual(r.put(b"12345"), 5)
        self.assertEqual(r.get(2), b"12")
        self.assertEqual(r.put(b"678"), 2)
        self.assertEqual(r.get(5), b"34567")
        self.assertEqual(len(r), 0)

    def test_peek_does_not_consume(self):
        r = RingBuffer(6)
        r.put(b"abcdef")
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"gh"), 2)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(4), b"efgh")
        self.assertEqual(r.peek(10), b"efgh")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"efgh")

    def test_wrap_around_peek(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.put(b"ef"), 2)
        self.assertEqual(r.peek(4), b"cdef")
        self.assertEqual(r.get(4), b"cdef")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(r.put(b""), 0)


if __name__ == "__main__":
    unittest.main()
