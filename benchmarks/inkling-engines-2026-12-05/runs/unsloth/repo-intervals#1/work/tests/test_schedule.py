import unittest
from schedule import merge


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])


if __name__ == "__main__":
    unittest.main()

from schedule import free_slots


class TestMergeFixed(unittest.TestCase):
    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching_intervals_merge(self):
        self.assertEqual(merge([(1, 4), (4, 7)]), [(1, 7)])
        self.assertEqual(merge([(4, 7), (1, 4)]), [(1, 7)])

    def test_drops_empty_intervals(self):
        self.assertEqual(merge([(2, 2), (5, 3), (1, 6)]), [(1, 6)])

    def test_sorted_output_with_gaps(self):
        self.assertEqual(merge([(10, 12), (1, 3), (20, 25), (2, 4)]), [(1, 4), (10, 12), (20, 25)])


class TestFreeSlots(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(free_slots([(2, 4)], 0, 6), [(0, 2), (4, 6)])

    def test_unsorted_overlapping_and_outside_window(self):
        self.assertEqual(free_slots([(8, 12), (0, 3), (2, 5)], 0, 10), [(5, 8)])

    def test_min_len_filter(self):
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10, min_len=3), [])
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10, min_len=2),
                         [(0, 2), (4, 6), (8, 10)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 0), (10, 20)], 0, 10), [(0, 10)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 0, 5), [(0, 5)])

    def test_full_coverage(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])
