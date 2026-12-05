import unittest
from schedule import merge


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])


if __name__ == "__main__":
    unittest.main()

from schedule import free_slots


class TestMergeFixed(unittest.TestCase):
    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (3, 4)]), [(1, 4), (5, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 2), (2, 3)]), [(1, 3)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(2, 2), (1, 4), (3, 3), (0, 1)]), [(0, 4)])

    def test_unsorted_overlap(self):
        self.assertEqual(merge([(2, 6), (1, 3), (4, 5)]), [(1, 6)])


class TestFreeSlots(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10), [(0, 2), (4, 6), (8, 10)])

    def test_unsorted_and_overlap(self):
        self.assertEqual(free_slots([(5, 9), (0, 2), (1, 6)], 0, 10), [(9, 10)])
        self.assertEqual(free_slots([(4, 6), (0, 2), (7, 9)], 0, 10), [(2, 4), (6, 7), (9, 10)])

    def test_extends_outside_window(self):
        self.assertEqual(free_slots([(-5, 3), (7, 20)], 0, 10), [(3, 7)])

    def test_min_len(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=3), [(4, 10)])

    def test_full_coverage(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 1, 5), [(1, 5)])

    def test_zero_min_len_drops_nothing(self):
        self.assertEqual(free_slots([(0, 1), (1, 2)], 0, 2), [])
