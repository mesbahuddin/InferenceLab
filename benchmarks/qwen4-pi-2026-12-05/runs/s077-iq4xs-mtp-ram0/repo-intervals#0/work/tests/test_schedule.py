import unittest
from schedule import free_slots, merge


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_is_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_nested_and_duplicates(self):
        self.assertEqual(merge([(1, 10), (2, 3), (1, 10), (4, 6)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (7, 3)]), [(2, 4)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_touching_chain_and_unsorted(self):
        self.assertEqual(merge([(4, 6), (2, 4), (0, 2), (8, 9)]), [(0, 6), (8, 9)])


class TestFreeSlots(unittest.TestCase):
    def test_gap_in_middle(self):
        self.assertEqual(free_slots([(0, 3), (5, 9)], 0, 10), [(3, 5), (9, 10)])

    def test_busy_unsorted_and_overlapping(self):
        self.assertEqual(free_slots([(7, 9), (0, 2), (1, 4)], 0, 10), [(4, 7), (9, 10)])

    def test_busy_extending_outside_window(self):
        self.assertEqual(free_slots([(-10, 2), (6, 20)], 0, 10), [(2, 6)])

    def test_window_fully_busy(self):
        self.assertEqual(free_slots([(0, 5)], 2, 4), [])
        self.assertEqual(free_slots([(0, 10)], 2, 4), [])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 1, 5), [(1, 5)])

    def test_window_only_gaps_at_edges(self):
        self.assertEqual(free_slots([(0, 2), (3, 5)], 0, 5), [(2, 3)])

    def test_min_len_filters(self):
        busy = [(0, 3), (5, 10)]  # only gap is [3, 5)
        self.assertEqual(free_slots(busy, 0, 10, min_len=2), [(3, 5)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=3), [])
        self.assertEqual(free_slots(busy, 0, 10, min_len=4), [])
        # gap longer than min_len is kept
        self.assertEqual(free_slots([(0, 1)], 0, 10, min_len=5), [(1, 10)])

    def test_min_len_exclusive_touching_gap_dropped(self):
        # gap [3,3) does not exist
        self.assertEqual(free_slots([(0, 3), (3, 7)], 0, 7, min_len=0), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(0, 5)], 4, 4), [])

    def test_multiple_gaps_sorted(self):
        self.assertEqual(free_slots([(2, 3), (5, 6)], 0, 10), [(0, 2), (3, 5), (6, 10)])

    def test_busy_outside_window_only(self):
        self.assertEqual(free_slots([(20, 30)], 0, 10), [(0, 10)])


if __name__ == "__main__":
    unittest.main()