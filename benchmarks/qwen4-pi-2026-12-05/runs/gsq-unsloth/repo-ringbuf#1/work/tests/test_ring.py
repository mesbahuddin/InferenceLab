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
        self.assertEqual(r.free(), 4)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"efgh"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_put_partial_when_full(self):
        r = RingBuffer(4)
        r.put(b"ab")
        self.assertEqual(r.put(b"cdefgh"), 2)
        self.assertEqual(r.get(4), b"abcd")

    def test_get_wraps_past_end(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)          # tail moves, head at 3
        self.assertEqual(r.put(b"de"), 2)   # writes indices 3 and 0 -> wraps
        self.assertEqual(r.get(4), b"cde")

    def test_put_wraps_past_end(self):
        r = RingBuffer(4)
        r.put(b"abcde"[:3])
        r.get(3)          # tail == head == 3
        self.assertEqual(r.put(b"xyz"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(3), b"xyz")

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"abcd")

    def test_peek_wraps(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)
        r.put(b"de")      # buffer now wraps: bytes c,d,e at 2,3,0
        self.assertEqual(r.peek(4), b"cde")
        self.assertEqual(r.get(4), b"cde")


if __name__ == "__main__":
    unittest.main()
