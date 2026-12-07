import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 6)]), [(1, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_empty_and_inverted_dropped(self):
        self.assertEqual(merge([(3, 3), (5, 2), (0, 4)]), [(0, 4)])
        self.assertEqual(merge([(4, 4), (6, 6)]), [])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 8)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_input_not_mutated(self):
        intervals = [(3, 5), (1, 3)]
        snapshot = list(intervals)
        merge(intervals)
        self.assertEqual(intervals, snapshot)

    def test_accepts_lists_and_tuples(self):
        self.assertEqual(merge([[1, 4], (2, 6)]), [(1, 6)])


class TestFreeSlots(unittest.TestCase):
    def test_no_busy_whole_window(self):
        self.assertEqual(free_slots([], 9, 17), [(9, 17)])

    def test_busy_overlapping_window_edges(self):
        self.assertEqual(free_slots([(0, 10), (16, 99)], 9, 17), [(10, 16)])

    def test_busy_entirely_outside_window(self):
        self.assertEqual(free_slots([(0, 5), (20, 30)], 9, 17), [(9, 17)])

    def test_busy_covers_whole_window(self):
        self.assertEqual(free_slots([(0, 20)], 9, 17), [])

    def test_overlapping_and_unsorted_busy(self):
        # busy merges to (8,13),(14,16); window [9,17) leaves gaps (13,14) and (16,17)
        self.assertEqual(free_slots([(14, 16), (8, 12), (11, 13)], 9, 17), [(13, 14), (16, 17)])

    def test_min_len_filter(self):
        busy = [(9, 12), (14, 17)]
        self.assertEqual(free_slots(busy, 9, 17, min_len=2), [(12, 14)])
        # gap exactly equal to min_len is kept
        self.assertEqual(free_slots(busy, 9, 17, min_len=2), [(12, 14)])
        self.assertEqual(free_slots([(9, 12), (15, 17)], 9, 17, min_len=4), [])

    def test_touching_busy_leaves_no_gap(self):
        self.assertEqual(free_slots([(9, 12), (12, 17)], 9, 17), [])

    def test_empty_busy_intervals_ignored(self):
        self.assertEqual(free_slots([(5, 5), (10, 10)], 9, 17), [(9, 17)])

    def test_invalid_window(self):
        self.assertEqual(free_slots([(1, 2)], 10, 10), [])
        self.assertEqual(free_slots([(1, 2)], 10, 5), [])


if __name__ == "__main__":
    unittest.main()
