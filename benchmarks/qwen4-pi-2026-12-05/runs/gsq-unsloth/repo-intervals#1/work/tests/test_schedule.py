import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_sorted_input(self):
        self.assertEqual(merge([(1, 5), (5, 10)]), [(1, 10)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(5, 10), (1, 5), (8, 12)]), [(1, 12)])

    def test_touching_intervals_merged(self):
        self.assertEqual(merge([(1, 5), (5, 10)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(3, 3), (1, 5)]), [(1, 5)])
        self.assertEqual(merge([(5, 3), (1, 2)]), [(1, 2)])

    def test_all_empty(self):
        self.assertEqual(merge([(3, 3), (5, 2)]), [])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_single_interval(self):
        self.assertEqual(merge([(2, 7)]), [(2, 7)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (3, 5)]), [(1, 10)])

    def test_multiple_touching(self):
        self.assertEqual(merge([(1, 2), (2, 3), (3, 4)]), [(1, 4)])

    def test_disjoint(self):
        self.assertEqual(merge([(1, 2), (4, 5)]), [(1, 2), (4, 5)])


class TestFreeSlots(unittest.TestCase):
    def test_basic_gap(self):
        self.assertEqual(free_slots([(1, 5)], 0, 10), [(0, 1), (5, 10)])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_busy_extends_outside(self):
        self.assertEqual(free_slots([(-5, 3), (7, 15)], 0, 10), [(3, 7)])

    def test_multiple_busy(self):
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10), [(0, 2), (4, 6), (8, 10)])

    def test_unsorted_busy(self):
        self.assertEqual(free_slots([(6, 8), (2, 4)], 0, 10), [(0, 2), (4, 6), (8, 10)])

    def test_overlapping_busy(self):
        self.assertEqual(free_slots([(1, 5), (3, 8)], 0, 10), [(0, 1), (8, 10)])

    def test_min_len_filters_short_gaps(self):
        # Gaps are (0,2), (4,6), (8,10) — all length 2, so min_len=3 filters all
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10, min_len=3), [])
        # With min_len=2 all gaps are kept
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10, min_len=2),
                         [(0, 2), (4, 6), (8, 10)])

    def test_min_len_zero_keeps_all(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=0), [(0, 2), (4, 10)])

    def test_min_len_boundary(self):
        # Gap is exactly 2, min_len=2 should keep it
        self.assertEqual(free_slots([(2, 4)], 0, 6, min_len=2), [(0, 2), (4, 6)])
        # Gap is exactly 2, min_len=3 should drop it
        self.assertEqual(free_slots([(2, 4)], 0, 6, min_len=3), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 5)], 5, 5), [])
        self.assertEqual(free_slots([(1, 5)], 10, 5), [])

    def test_busy_inside_window(self):
        self.assertEqual(free_slots([(3, 7)], 2, 8), [(2, 3), (7, 8)])

    def test_busy_touches_window_edge(self):
        self.assertEqual(free_slots([(5, 10)], 0, 10), [(0, 5)])

    def test_all_busy_no_gaps(self):
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 10), [])

    def test_empty_intervals_in_busy_dropped(self):
        # merge drops empty intervals, so free_slots should handle them
        self.assertEqual(free_slots([(3, 3), (1, 5)], 0, 10), [(0, 1), (5, 10)])


if __name__ == "__main__":
    unittest.main()