import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_buffer_reports_not_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(1)              # b"bc" remain, 2 slots free
        self.assertEqual(r.put(b"defg"), 2)  # only 2 fit, rest rejected
        self.assertEqual(r.get(4), b"bcde")

    def test_read_wraps_past_end(self):
        r = RingBuffer(4)
        r.put(b"abcde")       # only first 4 fit
        self.assertEqual(r.get(3), b"abc")
        self.assertEqual(r.put(b"de"), 2)    # wraps around storage
        self.assertEqual(r.get(4), b"dde")

    def test_peek_does_not_consume(self):
        r = RingBuffer(5)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(r.peek(10), b"hello")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(2), b"he")

    def test_peek_wraps(self):
        r = RingBuffer(4)
        r.put(b"abcdef")      # 'abcd' stored
        r.get(2)              # tail -> 'cd'
        r.put(b"gh")          # wraps, storage: a b g h -> logical "cdgh"
        self.assertEqual(r.peek(4), b"cdgh")
        self.assertEqual(r.get(4), b"cdgh")


if __name__ == "__main__":
    unittest.main()