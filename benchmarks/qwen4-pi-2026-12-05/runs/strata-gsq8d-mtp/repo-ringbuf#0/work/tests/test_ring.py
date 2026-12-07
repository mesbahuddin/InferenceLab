import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_full_buffer_reports_correct_length(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"efg"), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"efg"), 3)
        self.assertEqual(r.get(10), b"efg")

    def test_wrapping_reads(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"12345678"), 8)
        self.assertEqual(r.get(6), b"123456")
        self.assertEqual(r.put(b"AB"), 2)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"78AB")  # wraps past end of storage
        self.assertEqual(r.put(b"CDEFGHI"), 7)
        self.assertEqual(r.get(5), b"CDEFG")

    def test_peek(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"12345678"), 8)
        self.assertEqual(r.get(6), b"123456")
        self.assertEqual(r.put(b"ab"), 2)
        self.assertEqual(r.peek(4), b"78ab")
        self.assertEqual(len(r), 4)  # peek does not consume
        self.assertEqual(r.get(4), b"78ab")
        self.assertEqual(r.peek(10), b"")
        self.assertEqual(len(r), 0)

    def test_empty_peek(self):
        r = RingBuffer(4)
        self.assertEqual(r.peek(3), b"")


if __name__ == "__main__":
    unittest.main()
