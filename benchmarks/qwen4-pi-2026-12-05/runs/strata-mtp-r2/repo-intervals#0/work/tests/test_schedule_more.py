import unittest
from schedule import merge, free_slots


class TestMergeExtra(unittest.TestCase):
    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_unsorted_touching(self):
        self.assertEqual(merge([(5, 9), (1, 5), (9, 12)]), [(1, 12)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(2, 2), (5, 7), (3, 1)]), [(5, 7)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_already_sorted_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_unsorted_overlapping_busy(self):
        self.assertEqual(free_slots([(15, 25), (5, 10), (20, 30)], 0, 40),
                         [(0, 5), (10, 15), (30, 40)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(0, 5), (35, 40)], 5, 35), [(5, 35)])
        self.assertEqual(free_slots([(-10, 100)], 0, 50), [])

    def test_touching_busy(self):
        self.assertEqual(free_slots([(0, 10), (10, 20)], 0, 20), [])

    def test_min_len(self):
        busy = [(10, 15), (20, 25)]
        self.assertEqual(free_slots(busy, 0, 30, min_len=5),
                         [(0, 10), (15, 20), (25, 30)])
        self.assertEqual(free_slots(busy, 0, 30, min_len=6), [(0, 10)])
        self.assertEqual(free_slots(busy, 0, 30, min_len=11), [])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 5, 10), [(5, 10)])

    def test_zero_window(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])

    def test_gap_spanned_by_multiple_busy(self):
        self.assertEqual(free_slots([(0, 5), (5, 8), (12, 20)], 0, 20),
                         [(8, 12)])


if __name__ == "__main__":
    unittest.main()
