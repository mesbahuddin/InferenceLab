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
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)

    def test_put_partial_when_full(self):
        r = RingBuffer(4)
        r.put(b"ab")
        self.assertEqual(r.put(b"cdefg"), 2)
        self.assertEqual(r.get(4), b"abcd")

    def test_put_no_overwrite_of_unread_data(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"ef"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrapping_read(self):
        r = RingBuffer(6)
        self.assertEqual(r.put(b"abcde"), 5)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"fghi"), 4)
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"efghi")
        self.assertEqual(len(r), 0)

    def test_wrapping_write(self):
        r = RingBuffer(6)
        r.put(b"abcde")
        r.get(4)
        self.assertEqual(r.put(b"xyz"), 3)
        self.assertEqual(r.get(4), b"exyz")

    def test_peek(self):
        r = RingBuffer(6)
        r.put(b"abcdef")
        r.get(5)
        self.assertEqual(r.put(b"ghij"), 4)
        self.assertEqual(r.peek(5), b"fghij")
        # peek does not consume
        self.assertEqual(r.peek(5), b"fghij")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"fghij")
        self.assertEqual(r.peek(5), b"")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(r.put(b""), 0)


if __name__ == "__main__":
    unittest.main()
