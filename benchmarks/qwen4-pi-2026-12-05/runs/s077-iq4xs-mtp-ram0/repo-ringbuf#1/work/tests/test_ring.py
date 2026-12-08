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
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(r.put(b"xyz"), 0)
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(r.put(b"xyz"), 3)
        self.assertEqual(r.get(3), b"xyz")

    def test_wrap_around_read(self):
        r = RingBuffer(8)
        r.put(b"abcdef")
        r.get(4)                 # tail at index 4
        written = r.put(b"GH")   # fills 6,7 then wraps to 0
        self.assertEqual(written, 2)
        self.assertEqual(r.get(4), b"efGH")  # wraps past end of storage

    def test_wrap_around_full(self):
        r = RingBuffer(5)
        r.put(b"12345")
        self.assertEqual(r.get(3), b"123")
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(10), b"45abc")

    def test_peek_does_not_consume(self):
        r = RingBuffer(8)
        r.put(b"abcdef")
        r.get(4)
        r.put(b"GH")
        self.assertEqual(r.peek(4), b"efGH")
        self.assertEqual(r.peek(4), b"efGH")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"efGH")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.peek(4), b"")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(3), b"")
        self.assertEqual(r.peek(3), b"")
        self.assertEqual(r.put(b""), 0)


if __name__ == "__main__":
    unittest.main()