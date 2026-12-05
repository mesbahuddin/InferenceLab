import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")


if __name__ == "__main__":
    unittest.main()


class TestRingBuffer(unittest.TestCase):
    def test_full_buffer_reports_full(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"e"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_around_get(self):
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.get(1), b"a")
        r.put(b"def")  # wraps around; only 2 bytes fit
        self.assertEqual(r.get(5), b"bcde")
        self.assertEqual(len(r), 0)

    def test_peek_does_not_consume(self):
        r = RingBuffer(8)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.peek(100), b"hello")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(3), b"hel")
        self.assertEqual(r.peek(100), b"lo")

    def test_peek_empty_and_full_and_zero_capacity(self):
        r = RingBuffer(3)
        self.assertEqual(r.peek(2), b"")
        self.assertEqual(r.get(2), b"")
        r.put(b"abc")
        self.assertEqual(r.peek(2), b"ab")
        r0 = RingBuffer(0)
        self.assertEqual(r0.put(b"x"), 0)
        self.assertEqual(len(r0), 0)
        self.assertEqual(r0.get(1), b"")
        self.assertEqual(r0.peek(1), b"")
