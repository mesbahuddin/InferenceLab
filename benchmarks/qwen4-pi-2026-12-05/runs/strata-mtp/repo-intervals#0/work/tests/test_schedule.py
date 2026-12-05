import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])
        self.assertEqual(merge([(5, 9), (0, 2), (8, 9)]), [(0, 2), (5, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 8)]), [(1, 8)])
        self.assertEqual(merge([(5, 8), (1, 5)]), [(1, 8)])
        self.assertEqual(merge([(0, 1), (1, 2), (2, 3)]), [(0, 3)])

    def test_chained_overlap(self):
        self.assertEqual(merge([(1, 10), (2, 3), (3, 4)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (1, 2), (3, 2)]), [(1, 2)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_disjoint(self):
        self.assertEqual(merge([(0, 1), (5, 6)]), [(0, 1), (5, 6)])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10), [(0, 2), (4, 10)])

    def test_no_gaps(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 0), (10, 20)], 0, 10), [(0, 10)])
        self.assertEqual(free_slots([(10, 20)], 0, 10), [(0, 10)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(-5, 15)], 0, 10), [])

    def test_unsorted_and_overlapping_busy(self):
        busy = [(6, 8), (1, 3), (2, 5), (8, 10)]
        self.assertEqual(free_slots(busy, 0, 12), [(0, 1), (5, 6), (10, 12)])

    def test_min_len(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=7), [])
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=2), [(0, 2), (4, 10)])
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=1), [(0, 2), (4, 10)])
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=3), [(4, 10)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 3, 7), [(3, 7)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])

    def test_touching_busy_merged_for_gaps(self):
        self.assertEqual(free_slots([(1, 3), (3, 5)], 0, 6), [(0, 1), (5, 6)])

    def test_result_sorted(self):
        busy = [(8, 9), (4, 5)]
        self.assertEqual(free_slots(busy, 0, 12), [(0, 4), (5, 8), (9, 12)])


if __name__ == "__main__":
    unittest.main()