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
        """A completely full buffer must not report itself as empty."""
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)

    def test_put_never_overwrites_when_full(self):
        """put() must not overwrite unread data; it just writes fewer bytes."""
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        # buffer is now full — putting more should return 0
        self.assertEqual(r.put(b"ef"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_partial_put_when_full(self):
        """If only some space is free, put() writes only what fits."""
        r = RingBuffer(4)
        r.put(b"ab")          # 2 bytes stored
        self.assertEqual(r.put(b"cdef"), 2)  # only 2 bytes fit
        self.assertEqual(len(r), 4)
        self.assertEqual(r.get(4), b"abcd")

    def test_wrap_read(self):
        """Reads that wrap past the end of storage must return full length."""
        r = RingBuffer(8)
        r.put(b"abcdef")      # positions 0-5
        r.get(6)              # tail moves to 6, head at 6
        r.put(b"xyz")         # positions 6,7,0 (wraps)
        # stored: x y z a b c d e f? No — capacity is 8, so: x y z a b c
        # Actually head was at 6, put 3 bytes: buf[6]=x, buf[7]=y, buf[0]=z
        # tail is at 6, count is 3
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(3), b"xyz")

    def test_wrap_read_longer(self):
        """A read that spans the wrap boundary returns the right bytes."""
        r = RingBuffer(8)
        # Fill positions 6 and 7, then 0-3, so tail=6, head=4, count=6
        r.put(b"123456")      # pos 0-5, head=6, tail=0
        r.get(6)              # tail=6
        r.put(b"ABCDE")       # pos 6,7,0,1,2 — head=3, tail=6
        # Stored bytes from tail=6: buf[6]='A', buf[7]='B', buf[0]='C', buf[1]='D', buf[2]='E'
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"ABCDE")

    def test_peek_does_not_consume(self):
        """peek() returns the same bytes as get() but leaves them in place."""
        r = RingBuffer(8)
        r.put(b"hello")
        self.assertEqual(r.peek(3), b"hel")
        self.assertEqual(r.peek(3), b"hel")  # same again
        self.assertEqual(len(r), 5)          # still 5
        self.assertEqual(r.get(5), b"hello")

    def test_peek_wrap(self):
        """peek() handles wrap correctly."""
        r = RingBuffer(4)
        r.put(b"abcd")        # head=4→0, tail=0
        r.get(2)              # tail=2
        r.put(b"ef")          # pos 2,3 — head=2
        # stored: c d e f
        self.assertEqual(r.peek(4), b"cdef")
        self.assertEqual(r.get(4), b"cdef")

    def test_peek_clamps_to_available(self):
        """peek(n) where n > available returns only what's there."""
        r = RingBuffer(4)
        r.put(b"abc")
        self.assertEqual(r.peek(10), b"abc")

    def test_empty_buffer(self):
        r = RingBuffer(4)
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)
        self.assertEqual(r.get(1), b"")
        self.assertEqual(r.peek(1), b"")


if __name__ == "__main__":
    unittest.main()