import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_buffer_reports_full(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcde"), 4)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"e"), 1)
        self.assertEqual(r.get(1), b"e")

    def test_wrapping_read(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(2), b"ab")   # tail=2
        r.put(b"efgh")                      # wraps: writes "cd" at 2,3 then "ef" at 0,1
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(r.get(1), b"")

    def test_wrap_around_many_cycles(self):
        r = RingBuffer(8)
        for i in range(100):
            chunk = bytes([i % 251]) * 5
            self.assertEqual(r.put(chunk), 5)
            self.assertEqual(r.get(5), chunk)
        # leave some wrapped data behind
        r.put(b"wrapped")
        self.assertEqual(r.get(3), b"wra")
        self.assertEqual(r.peek(4), b"pped")
        self.assertEqual(r.get(4), b"pped")

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcdef")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(3), b"abc")
        self.assertEqual(r.peek(10), b"abcd")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"abcd")

    def test_peek_wraps(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)
        r.put(b"de")           # buffer holds "cde"
        self.assertEqual(r.peek(3), b"cde")
        self.assertEqual(len(r), 3)

    def test_empty(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(2), b"")
        self.assertEqual(r.peek(2), b"")


if __name__ == "__main__":
    unittest.main()