import random
import unittest

from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")

    def test_fill_exactly_to_capacity(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcd"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        # full: put returns 0, writes nothing
        self.assertEqual(r.put(b"x"), 0)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(4), b"abcd")
        # empty again after draining
        self.assertEqual(r.get(4), b"abcd")
        self.assertEqual(len(r), 0)
        self.assertEqual(r.free(), 4)

    def test_partial_put_when_nearly_full(self):
        r = RingBuffer(5)
        r.put(b"abc")
        self.assertEqual(r.put(b"defgh"), 2)  # only 2 fit
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"abcde")
        # remaining "fghi" is not lost
        self.assertEqual(r.put(b"fghi"), 4)
        self.assertEqual(r.get(4), b"fghi")

    def test_put_never_overwrites_unread_data(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        self.assertEqual(r.put(b"xyz"), 0)
        self.assertEqual(r.get(4), b"abcd")

    def test_edge_cases_n0_empty_and_oversized(self):
        r = RingBuffer(3)
        self.assertEqual(r.get(0), b"")
        self.assertEqual(r.peek(0), b"")
        self.assertEqual(r.get(5), b"")          # get on empty
        self.assertEqual(r.peek(5), b"")
        self.assertEqual(r.put(b""), 0)
        r.put(b"ab")
        self.assertEqual(r.get(10), b"ab")       # n larger than len
        self.assertEqual(r.peek(10), b"")        # now empty

    def test_peek_does_not_consume(self):
        r = RingBuffer(4)
        r.put(b"hey")
        self.assertEqual(r.peek(2), b"he")
        self.assertEqual(r.peek(2), b"he")       # repeatable
        self.assertEqual(r.get(3), b"hey")
        self.assertEqual(r.peek(3), b"")

    def test_get_across_wraparound(self):
        r = RingBuffer(4)
        r.put(b"abcd")
        r.get(2)                                 # tail @ 2
        r.put(b"efgh")                           # e,f wrap to idx 0,1: buf = [ef, cd]
        self.assertEqual(len(r), 4)
        self.assertEqual(r.peek(4), b"cdef")     # reads across end of storage (2,3,0,1)
        self.assertEqual(r.get(4), b"cdef")
        self.assertEqual(len(r), 0)

    def test_randomized_against_reference(self):
        rng = random.Random(1234)
        for capacity in (1, 2, 7, 16):
            r = RingBuffer(capacity)
            ref = bytearray()
            alphabet = b"abcdefghij"
            for _ in range(500):
                if rng.random() < 0.5:
                    data = bytes(rng.choices(alphabet, k=rng.randrange(0, capacity + 2)))
                    written = r.put(data)
                    self.assertLessEqual(written, len(data))
                    ref.extend(data[:written])
                else:
                    n = rng.randrange(0, capacity + 2)
                    expected = bytes(ref[:n])
                    self.assertEqual(r.peek(n), expected)
                    got = r.get(n)
                    self.assertEqual(got, expected)
                    del ref[:n]
                self.assertEqual(len(r), len(ref))
                self.assertEqual(r.free(), capacity - len(ref))
            # drain and confirm final state is consistent
            remaining = bytes(ref)
            self.assertEqual(r.get(len(remaining) + 5), remaining)
            self.assertEqual(len(r), 0)
            self.assertEqual(r.free(), capacity)
            self.assertEqual(r.get(1), b"")
            self.assertEqual(r.peek(1), b"")


if __name__ == "__main__":
    unittest.main()