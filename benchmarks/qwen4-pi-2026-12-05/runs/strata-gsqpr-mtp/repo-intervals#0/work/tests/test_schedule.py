import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching(self):
        self.assertEqual(merge([(1, 5), (5, 10)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (1, 3), (4, 4)]), [(1, 3)])

    def test_start_equals_end_dropped(self):
        self.assertEqual(merge([(3, 3)]), [])

    def test_already_sorted(self):
        self.assertEqual(merge([(1, 3), (5, 7), (9, 11)]), [(1, 3), (5, 7), (9, 11)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 5)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_single_interval(self):
        self.assertEqual(merge([(2, 5)]), [(2, 5)])

    def test_multiple_touching(self):
        self.assertEqual(merge([(1, 3), (3, 5), (5, 7)]), [(1, 7)])

    def test_complex_unsorted(self):
        self.assertEqual(merge([(5, 7), (1, 3), (3, 5), (8, 10)]), [(1, 7), (8, 10)])


class TestFreeSlots(unittest.TestCase):
    def test_no_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_gap_in_middle(self):
        self.assertEqual(free_slots([(0, 3), (5, 10)], 0, 10), [(3, 5)])

    def test_busy_extends_outside_window(self):
        self.assertEqual(free_slots([(-5, 2), (7, 15)], 0, 10), [(2, 7)])

    def test_overlapping_busy(self):
        self.assertEqual(free_slots([(0, 5), (3, 8)], 0, 10), [(8, 10)])

    def test_min_len_filters(self):
        self.assertEqual(free_slots([(0, 3), (5, 10)], 0, 10, min_len=3), [])

    def test_min_len_keeps_large_gap(self):
        self.assertEqual(free_slots([(0, 2), (7, 10)], 0, 10, min_len=3), [(2, 7)])

    def test_min_len_zero_keeps_all(self):
        self.assertEqual(free_slots([(0, 3), (4, 10)], 0, 10, min_len=0), [(3, 4)])

    def test_unsorted_busy_input(self):
        self.assertEqual(free_slots([(5, 8), (0, 3)], 0, 10), [(3, 5), (8, 10)])

    def test_busy_outside_window_entirely(self):
        self.assertEqual(free_slots([(15, 20)], 0, 10), [(0, 10)])

    def test_busy_touching_window_edge(self):
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 10), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([], 5, 5), [])

    def test_min_len_exact(self):
        self.assertEqual(free_slots([(0, 4), (6, 10)], 0, 10, min_len=2), [(4, 6)])

    def test_multiple_gaps(self):
        self.assertEqual(
            free_slots([(0, 2), (4, 6), (8, 10)], 0, 10),
            [(2, 4), (6, 8)],
        )

    def test_busy_fully_covers_window(self):
        self.assertEqual(free_slots([(-10, 100)], 0, 10), [])


if __name__ == "__main__":
    unittest.main()