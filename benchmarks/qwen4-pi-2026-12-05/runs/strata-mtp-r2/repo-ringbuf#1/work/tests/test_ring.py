import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_not_empty(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_partial_and_no_overwrite(self):
        r = RingBuffer(3)
        self.assertEqual(r.put(b"abcde"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.put(b"f"), 0)  # never overwrites unread data
        self.assertEqual(r.get(5), b"abc")

    def test_wrap_get(self):
        r = RingBuffer(4)
        r.put(b"ab")
        r.get(2)
        r.put(b"cdef")  # fills the buffer; head wrapped to index 0
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"cdef")

    def test_get_wrapping_past_end(self):
        r = RingBuffer(5)
        r.put(b"123")
        r.get(2)
        r.put(b"45")
        self.assertEqual(r.get(4), b"345")
        self.assertEqual(len(r), 0)

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        r.get(2)
        r.put(b"ef")  # stored: b"efab"? no: b"cd" then write ef -> b"cdef"
        self.assertEqual(r.peek(10), b"cdef")
        self.assertEqual(r.peek(2), b"cd")
        self.assertEqual(len(r), 4)  # peek consumed nothing
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(len(r), 0)


if __name__ == "__main__":
    unittest.main()
