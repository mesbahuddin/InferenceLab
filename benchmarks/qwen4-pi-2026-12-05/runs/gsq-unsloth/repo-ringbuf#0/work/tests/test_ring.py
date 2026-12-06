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

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        r.put(b"ab")
        self.assertEqual(r.put(b"cdefghij"), 2)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_get_wraps_past_end(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)          # tail at 'c' (idx 2), head at idx 3, count = 1
        r.put(b"de")      # 'd' at idx 3, 'e' wraps to idx 0, count = 3
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(3), b"cde")
        self.assertEqual(len(r), 0)

    def test_put_wraps(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(4)
        self.assertEqual(r.put(b"XYZ"), 3)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"eXYZ")

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        r.get(2)          # tail at idx 2, count = 2
        r.put(b"ef")      # 'e' at idx 0, 'f' at idx 1 -> buf = "efcd"
        self.assertEqual(r.peek(4), b"cdef")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(10), b"cdef")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(2), b"cd")
        self.assertEqual(r.get(2), b"cd")
        self.assertEqual(r.peek(2), b"ef")
        self.assertEqual(len(r), 2)

    def test_empty(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")


if __name__ == "__main__":
    unittest.main()