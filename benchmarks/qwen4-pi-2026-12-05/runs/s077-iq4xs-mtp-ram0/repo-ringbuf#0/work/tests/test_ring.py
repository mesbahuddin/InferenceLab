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

    def test_put_full_is_noop(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"ef"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrapping_read(self):
        r = RingBuffer(5)
        r.put(b"abc")
        r.get(2)                 # tail = 2
        self.assertEqual(r.put(b"de"), 2)   # wraps: indices 3,4
        self.assertEqual(r.put(b"fgh"), 2)  # 2 free slots, writes "fg"
        self.assertEqual(r.get(5), b"cdefg")

    def test_put_wrapping_read_full(self):
        r = RingBuffer(4)
        r.put(b"abcdef")          # writes abcd, 3 bytes dropped
        r.get(3)                  # tail = 3, count = 1 ('d')
        self.assertEqual(r.put(b"xyz"), 3)
        self.assertEqual(r.get(4), b"dxyz")

    def test_peek_does_not_consume(self):
        r = RingBuffer(8)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(r.peek(100), b"hello")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(2), b"he")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.get(3), b"llo")

    def test_peek_on_wrapped_data(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(4)
        r.put(b"fg")
        self.assertEqual(r.peek(3), b"efg")
        self.assertEqual(r.get(3), b"efg")


if __name__ == "__main__":
    unittest.main()
