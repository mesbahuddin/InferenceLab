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

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"ef"), 2)
        self.assertEqual(r.get(2), b"ef")

    def test_put_wraps_and_preserves_fifo_order(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abcde"), 5)
        self.assertEqual(r.get(2), b"ab")
        # head=5, tail=2, free=5
        self.assertEqual(r.put(b"12345"), 5)  # writes 1,2,3,4,5 at 5,6,7,0,1
        self.assertEqual(len(r), 8)
        self.assertEqual(r.get(8), b"cde12345")

    def test_get_wraps_around_end(self):
        r = RingBuffer(6)
        r.put(b"abcd")           # a b c d at 0..3
        self.assertEqual(r.get(4), b"abcd")   # tail back to 0
        self.assertEqual(r.put(b"ef"), 2)     # e,f at 4,5
        self.assertEqual(r.put(b"gh"), 2)     # g,h at 0,1
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"efgh")
        self.assertEqual(len(r), 0)

    def test_wrap_single_byte_reads(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(3)
        r.put(b"de")   # d at 3, e at 0
        self.assertEqual(len(r), 2)
        self.assertEqual(r.get(2), b"de")

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.peek(2), b"cd")

    def test_peek_wraps(self):
        r = RingBuffer(6)
        r.put(b"abcd")
        r.get(4)
        r.put(b"ef")   # e,f at 4,5
        r.put(b"gh")   # g,h at 0,1 -> FIFO order: e f g h
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(4), b"efgh")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"efgh")

    def test_peek_and_get_bounded_by_available(self):
        r = RingBuffer(4)
        r.put(b"ab")
        self.assertEqual(r.peek(10), b"ab")
        self.assertEqual(r.get(10), b"ab")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(r.get(3), b"")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(2), b"")
        self.assertEqual(r.peek(2), b"")

    def test_put_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b""), 0)


if __name__ == "__main__":
    unittest.main()