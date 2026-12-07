import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (3, 5)]), [(1, 10)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 1), (0, 2)]), [(0, 2)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_touching_and_overlapping(self):
        self.assertEqual(merge([(5, 7), (2, 5), (7, 9)]), [(2, 9)])


class TestFreeSlots(unittest.TestCase):
    def test_empty_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_gap_in_middle(self):
        self.assertEqual(free_slots([(0, 2), (5, 10)], 0, 10), [(2, 5)])

    def test_busy_extends_outside_window(self):
        self.assertEqual(free_slots([(-5, 3), (8, 20)], 0, 10), [(3, 8)])

    def test_unsorted_and_overlapping_busy(self):
        self.assertEqual(free_slots([(7, 9), (1, 4), (3, 6)], 0, 12),
                         [(0, 1), (6, 7), (9, 12)])

    def test_busy_covers_whole_window(self):
        self.assertEqual(free_slots([(0, 20)], 5, 10), [])

    def test_min_len(self):
        self.assertEqual(free_slots([(0, 2), (5, 10)], 0, 10, min_len=4), [])
        self.assertEqual(free_slots([(0, 2), (5, 10)], 0, 10, min_len=3), [(2, 5)])

    def test_min_len_boundary(self):
        self.assertEqual(free_slots([(2, 4)], 0, 6, min_len=2), [(0, 2), (4, 6)])
        self.assertEqual(free_slots([(2, 4)], 0, 6, min_len=3), [])

    def test_touching_busy_merged(self):
        self.assertEqual(free_slots([(0, 2), (2, 4)], 0, 6), [(4, 6)])


if __name__ == "__main__":
    unittest.main()