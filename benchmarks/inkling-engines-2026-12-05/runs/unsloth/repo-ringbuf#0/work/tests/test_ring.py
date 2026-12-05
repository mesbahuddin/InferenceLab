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


class TestRingEdgeCases(unittest.TestCase):
    def test_full_buffer_len_and_free(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"xx"), 0)  # never overwrites unread data
        self.assertEqual(r.get(4), b"abcd")

    def test_wraparound_get(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.get(3), b"abc")
        # tail = 3; write wraps around
        self.assertEqual(r.put(b"xyzw"), 3)  # 3 slots free
        self.assertEqual(r.get(4), b"dxyz")

    def test_wraparound_full_cycle(self):
        r = RingBuffer(5)
        r.put(b"abcde")
        r.get(2)               # tail -> 2
        self.assertEqual(r.put(b"fghij"), 2)  # only 2 slots free
        self.assertEqual(r.get(5), b"cdefg")

    def test_peek_does_not_consume(self):
        r = RingBuffer(8)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(r.peek(100), b"hello")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(2), b"he")
        self.assertEqual(r.peek(3), b"llo")

    def test_peek_zero_and_negative(self):
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.peek(-1), b"")
        self.assertEqual(len(r), 3)

    def test_get_more_than_available(self):
        r = RingBuffer(8)
        r.put(b"abc")
        self.assertEqual(r.get(10), b"abc")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(5), b"")

    def test_empty_capacity(self):
        r = RingBuffer(0)
        self.assertEqual(r.put(b"abc"), 0)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.get(1), b"")
        self.assertEqual(r.peek(1), b"")

    def test_fifo_order_after_interleaved_ops(self):
        r = RingBuffer(6)
        r.put(b"abcdef")
        self.assertEqual(r.get(4), b"abcd")
        r.put(b"ghi")
        self.assertEqual(r.get(5), b"efghi")
