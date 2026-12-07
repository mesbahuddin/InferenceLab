import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_intervals_merged(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])
        self.assertEqual(merge([(5, 7), (1, 3), (3, 5)]), [(1, 7)])

    def test_empty_intervals_dropped_and_no_neighbour_merge(self):
        # (2, 2) is empty and must not bridge (1, 2) and (2, 3)... but those
        # touch, so they merge with each other. Use a genuine gap instead.
        self.assertEqual(merge([(1, 2), (2, 2), (4, 6)]), [(1, 2), (4, 6)])
        self.assertEqual(merge([(5, 5), (1, 3), (3, 4)]), [(1, 4)])
        # An empty interval inside a chain must not cause a merge:
        self.assertEqual(merge([(0, 1), (1, 1), (3, 4)]), [(0, 1), (3, 4)])

    def test_nested_intervals(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 6)]), [(1, 10)])

    def test_empty_list(self):
        self.assertEqual(merge([]), [])

    def test_input_not_mutated(self):
        data = [(3, 8), (1, 5), (2, 2)]
        snapshot = list(data)
        merge(data)
        self.assertEqual(data, snapshot)


class TestFreeSlots(unittest.TestCase):
    def test_no_busy_whole_window(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_busy_extending_before_and_after_window(self):
        self.assertEqual(free_slots([(-5, 2), (8, 20)], 0, 10), [(2, 8)])

    def test_busy_entirely_outside_window(self):
        self.assertEqual(free_slots([(-10, -5), (12, 20)], 0, 10), [(0, 10)])
        self.assertEqual(free_slots([(0, 2), (6, 8)], 2, 6), [(2, 6)])

    def test_busy_covering_whole_window(self):
        self.assertEqual(free_slots([(-10, 10)], 0, 10), [])
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_overlapping_unsorted_busy(self):
        busy = [(5, 7), (0, 3), (2, 4), (9, 20)]
        self.assertEqual(free_slots(busy, 0, 10), [(4, 5), (7, 9)])

    def test_min_len_filtering(self):
        busy = [(2, 4), (6, 8)]
        # gaps: (0,2) len 2, (4,6) len 2, (8,10) len 2
        self.assertEqual(free_slots(busy, 0, 10, min_len=2), [(0, 2), (4, 6), (8, 10)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=3), [])
        # gap exactly equal to min_len is kept
        self.assertEqual(free_slots([(1, 2)], 0, 5, min_len=1), [(0, 1), (2, 5)])
        self.assertEqual(free_slots([(1, 2)], 0, 5, min_len=5), [])

    def test_touching_busy_no_zero_length_gap(self):
        self.assertEqual(free_slots([(1, 3), (3, 5)], 0, 6), [(0, 1), (5, 6)])
        self.assertEqual(free_slots([(0, 2), (2, 4)], 0, 6), [(4, 6)])

    def test_empty_busy_intervals_ignored(self):
        self.assertEqual(free_slots([(3, 3), (5, 5)], 0, 6), [(0, 6)])

    def test_start_ge_end_returns_empty(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])
        self.assertEqual(free_slots([(1, 2)], 7, 3), [])

    def test_min_len_zero_never_returns_zero_length_gap(self):
        # busy covers everything -> no gaps at all
        self.assertEqual(free_slots([(0, 3), (3, 6), (6, 9)], 0, 9, min_len=0), [])


if __name__ == "__main__":
    unittest.main()