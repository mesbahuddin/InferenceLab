import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 4)]), [(1, 4), (5, 9)])

    def test_touching_intervals_merged(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (7, 6), (0, 2)]), [(0, 2)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_nested_intervals(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 6)]), [(1, 10)])

    def test_input_not_mutated(self):
        intervals = [(5, 9), (1, 3)]
        copy = list(intervals)
        merge(intervals)
        self.assertEqual(intervals, copy)


class TestFreeSlots(unittest.TestCase):
    def test_no_busy_whole_window(self):
        self.assertEqual(free_slots([], 0, 60), [(0, 60)])

    def test_busy_unsorted_and_overlapping(self):
        self.assertEqual(
            free_slots([(10, 20), (0, 5), (15, 30), (40, 50)], 0, 60),
            [(5, 10), (30, 40), (50, 60)],
        )

    def test_busy_extending_outside_window(self):
        self.assertEqual(
            free_slots([(-20, 5), (30, 100)], 0, 60),
            [(5, 30)],
        )

    def test_busy_fully_covering_window(self):
        self.assertEqual(free_slots([(0, 100)], 10, 20), [])

    def test_busy_entirely_outside_window(self):
        self.assertEqual(
            free_slots([(60, 70), (-20, -10)], 0, 60),
            [(0, 60)],
        )

    def test_touching_busy_no_zero_length_gap(self):
        self.assertEqual(free_slots([(0, 10), (10, 20)], 0, 30), [(20, 30)])

    def test_min_len_filtering(self):
        busy = [(10, 20), (0, 5), (15, 30), (40, 50)]
        self.assertEqual(free_slots(busy, 0, 60, min_len=10), [(30, 40), (50, 60)])

    def test_min_len_exact_gap_kept(self):
        # Gap (20, 30) has length exactly 10 -> kept; gap (5, 10) dropped.
        self.assertEqual(free_slots([(0, 5), (10, 20)], 0, 30, min_len=10), [(20, 30)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 10, 10), [])
        self.assertEqual(free_slots([(1, 2)], 20, 10), [])


if __name__ == "__main__":
    unittest.main()