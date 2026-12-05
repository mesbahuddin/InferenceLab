import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_reports_capacity(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(10), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_never_overwrites_unread(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.put(b"cd"), 2)  # only 2 slots are free
        self.assertEqual(r.get(10), b"cdcd")
        self.assertEqual(len(r), 0)

    def test_wrapping_read(self):
        r = RingBuffer(8)
        r.put(b"abc")
        r.get(3)
        r.put(b"defgh")
        # tail=3, data wraps past end of storage
        self.assertEqual(r.get(4), b"defg")
        self.assertEqual(r.get(4), b"h")

    def test_wrapping_get_and_put(self):
        r = RingBuffer(8)
        r.put(b"12345678")
        self.assertEqual(r.get(6), b"123456")
        self.assertEqual(r.put(b"abcdefgh"), 6)
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"78abcdef")

    def test_peek(self):
        r = RingBuffer(8)
        r.put(b"abc")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 3)          # peek does not consume
        self.assertEqual(r.peek(10), b"abc")
        self.assertEqual(r.get(2), b"ab")
        r.get(1)
        r.put(b"defgh")                       # wraps: tail at 2, head at 4
        self.assertEqual(r.peek(10), b"defgh")
        self.assertEqual(r.get(6), b"defgh")
        self.assertEqual(r.peek(3), b"")


if __name__ == "__main__":
    unittest.main()
