import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_buffer_not_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_never_overwrites_unread(self):
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.put(b"defgh"), 1)  # only 1 byte fits
        self.assertEqual(r.get(4), b"abcd")

    def test_wrapping_read(self):
        r = RingBuffer(4)
        r.put(b"abc")
        r.get(2)               # tail at index 2
        self.assertEqual(r.put(b"defg"), 3)  # wraps around storage
        self.assertEqual(r.get(4), b"cdef")

    def test_wrap_around_repeated(self):
        r = RingBuffer(4)
        r.put(b"wxyz")
        # expected stream of bytes: initial fill, then 0..49
        expected = [ord(c) for c in "wxyz"] + [i % 256 for i in range(50)]
        for k in range(50):
            self.assertEqual(r.get(1), bytes([expected[k]]))
            self.assertEqual(r.put(bytes([expected[k + 4]])), 1)
            self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), bytes(expected[50:54]))
        self.assertEqual(len(r), 0)

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(r.peek(2), b"ab")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(2), b"ab")

    def test_peek_wrapping(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        r.get(2)
        r.put(b"ef")  # wraps: buf now has e,f at front, a,b at tail
        self.assertEqual(r.peek(3), b"cde")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(3), b"cde")
        self.assertEqual(r.get(2), b"f")


if __name__ == "__main__":
    unittest.main()
