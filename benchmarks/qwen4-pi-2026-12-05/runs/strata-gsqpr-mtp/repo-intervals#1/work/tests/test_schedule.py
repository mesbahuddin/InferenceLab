import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_touching_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 5)]), [(1, 9)])

    def test_contained_and_chained(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 6), (6, 7)]), [(1, 10)])

    def test_disjoint_sorted_output(self):
        self.assertEqual(merge([(7, 9), (1, 2), (10, 11)]), [(1, 2), (7, 9), (10, 11)])

    def test_empty_and_invalid_dropped(self):
        self.assertEqual(merge([(2, 2), (3, 1), (0, 4)]), [(0, 4)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(0, 3), (5, 8)], 0, 10), [(3, 5), (8, 10)])

    def test_unsorted_overlapping_busy(self):
        self.assertEqual(free_slots([(5, 8), (0, 3), (2, 6)], 0, 10), [(8, 10)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 1), (20, 30)], 0, 10), [(1, 10)])

    def test_busy_fully_covers_window(self):
        self.assertEqual(free_slots([(0, 100)], 5, 10), [])

    def test_busy_outside_window_entirely(self):
        self.assertEqual(free_slots([(50, 60)], 0, 10), [(0, 10)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 2, 5), [(2, 5)])

    def test_min_len_filters_short_gaps(self):
        busy = [(0, 2), (4, 6)]
        self.assertEqual(free_slots(busy, 0, 10, min_len=3), [(6, 10)])

    def test_min_len_keeps_exact_length(self):
        busy = [(0, 2), (5, 10)]
        self.assertEqual(free_slots(busy, 0, 10, min_len=3), [(2, 5)])

    def test_min_len_zero_keeps_all(self):
        self.assertEqual(free_slots([(0, 2), (4, 10)], 0, 10, min_len=0), [(2, 4)])

    def test_window_clips_busy(self):
        self.assertEqual(free_slots([(1, 4)], 2, 8), [(4, 8)])

    def test_touching_busy_merged(self):
        self.assertEqual(free_slots([(0, 3), (3, 5)], 0, 10), [(5, 10)])


if __name__ == "__main__":
    unittest.main()