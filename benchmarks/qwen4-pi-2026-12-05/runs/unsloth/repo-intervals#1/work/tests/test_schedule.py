import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (7, 9)]), [(1, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])
        self.assertEqual(merge([(5, 9), (1, 5)]), [(1, 9)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (8, 3)]), [(2, 4)])

    def test_disjoint_sorted(self):
        self.assertEqual(merge([(1, 2), (10, 12)]), [(1, 2), (10, 12)])

    def test_input_not_mutated_order_needed(self):
        intervals = [(10, 12), (1, 2), (1, 5)]
        merge(intervals)
        self.assertEqual(intervals, [(10, 12), (1, 2), (1, 5)])


class TestFreeSlots(unittest.TestCase):
    def test_no_busy(self):
        self.assertEqual(free_slots([], 3, 7), [(3, 7)])

    def test_basic_gaps(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_unsorted_overlap_and_outside(self):
        busy = [(15, 25), (5, 15), (-10, 1), (100, 200)]
        self.assertEqual(free_slots(busy, 0, 30), [(1, 5), (25, 30)])

    def test_busy_fully_covering_window(self):
        self.assertEqual(free_slots([(0, 100)], 10, 20), [])

    def test_min_len_filters(self):
        self.assertEqual(free_slots([(10, 20)], 0, 25, min_len=6), [(0, 10)])
        self.assertEqual(free_slots([(10, 20)], 0, 25, min_len=10), [(0, 10)])

    def test_min_len_zero_keeps_zero_len_free(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 10, min_len=0), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])
        self.assertEqual(free_slots([(1, 2)], 5, 3), [])

    def test_busy_extends_both_sides(self):
        self.assertEqual(free_slots([(-5, 2), (3, 50)], 0, 10), [(2, 3)])

    def test_multiple_gaps_sorted(self):
        self.assertEqual(free_slots([(2, 3), (5, 6), (8, 9)], 0, 10),
                         [(0, 2), (3, 5), (6, 8), (9, 10)])


if __name__ == "__main__":
    unittest.main()