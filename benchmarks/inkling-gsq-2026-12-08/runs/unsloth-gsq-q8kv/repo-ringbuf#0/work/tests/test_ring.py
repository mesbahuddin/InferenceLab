import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"e"), 0)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_around(self):
        r = RingBuffer(6)
        r.put(b"abc")
        r.get(2)                 # tail advances, leaves "c"
        r.put(b"def")           # wraps head
        self.assertEqual(r.get(6), b"cdef")

    def test_get_wraps_past_end(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(1)                 # tail = 1
        self.assertEqual(r.get(4), b"bcde")

    def test_peek(self):
        r = RingBuffer(8)
        r.put(b"abc")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 3)
        self.assertEqual(r.peek(10), b"abc")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.peek(5), b"c")

    def test_peek_wraps_past_end(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(1)
        self.assertEqual(r.peek(4), b"bcde")
        self.assertEqual(len(r), 4)

    def test_partial_put(self):
        r = RingBuffer(3)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(r.put(b"def"), 0)
        r.get(1)
        self.assertEqual(r.put(b"def"), 1)
        self.assertEqual(r.get(3), b"bcd")


if __name__ == "__main__":
    unittest.main()
