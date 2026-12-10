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
        self.assertEqual(merge([(5, 9), (1, 4), (3, 6)]), [(1, 9)])

    def test_touching_intervals_merge(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(2, 2), (1, 4), (5, 5)]), [(1, 4)])

    def test_sorted_output(self):
        self.assertEqual(merge([(8, 10), (1, 2)]), [(1, 2), (8, 10)])


class TestFreeSlots(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(free_slots([(2, 4)], 0, 6), [(0, 2), (4, 6)])

    def test_busy_unsorted_overlapping_and_outside_window(self):
        busy = [(5, 9), (0, 2), (3, 4)]
        self.assertEqual(free_slots(busy, 1, 7, 0), [(2, 3), (4, 5)])

    def test_min_len(self):
        self.assertEqual(free_slots([(2, 4)], 0, 6, min_len=3), [])

    def test_no_gaps(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(0, 5)], 3, 3), [])
