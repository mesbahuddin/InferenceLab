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

    def test_put_never_overwrites_unread(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(r.get(6), b"abcd")
        self.assertEqual(len(r), 0)

    def test_wrapping_write_and_read(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.put(b"wxyz"), 2)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"cdwx")
        self.assertEqual(r.put(b"yz"), 2)
        self.assertEqual(r.get(2), b"yz")
        self.assertEqual(len(r), 0)

    def test_peek(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(2), b"ab")
        r.put(b"ef")
        # wraps around the end of storage
        self.assertEqual(r.peek(4), b"cdef")
        self.assertEqual(r.peek(10), b"cdef")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(r.peek(2), b"")

    def test_put_empty_and_large(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b""), 0)
        self.assertEqual(r.put(b"12345678"), 4)


if __name__ == "__main__":
    unittest.main()
