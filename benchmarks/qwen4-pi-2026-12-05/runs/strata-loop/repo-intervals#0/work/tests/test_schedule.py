import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 6)]), [(1, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 4), (4, 7)]), [(1, 7)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 3), (4, 4)]), [(2, 3)])

    def test_disjoint_sorted_output(self):
        self.assertEqual(merge([(7, 9), (1, 2)]), [(1, 2), (7, 9)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_all_empty(self):
        self.assertEqual(merge([(3, 3), (4, 2)]), [])


class TestFreeSlots(unittest.TestCase):
    def test_gap_inside_window(self):
        self.assertEqual(free_slots([(0, 2), (5, 10)], 0, 12), [(2, 5), (10, 12)])

    def test_busy_extends_outside_window(self):
        self.assertEqual(free_slots([(-5, 3), (4, 100)], 0, 10), [(3, 4)])

    def test_unsorted_and_overlapping_busy(self):
        self.assertEqual(free_slots([(6, 8), (0, 3), (1, 5)], 0, 10), [(5, 6), (8, 10)])

    def test_full_window_busy(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 2, 6), [(2, 6)])

    def test_min_len_filters(self):
        self.assertEqual(
            free_slots([(0, 2), (5, 8)], 0, 10, min_len=3), [(2, 5)]
        )

    def test_min_len_exact(self):
        self.assertEqual(free_slots([(0, 2), (4, 10)], 0, 10, min_len=2), [(2, 4)])

    def test_min_len_zero_keeps_all(self):
        self.assertEqual(free_slots([(0, 2), (4, 10)], 0, 10, min_len=0), [(2, 4)])


if __name__ == "__main__":
    unittest.main()