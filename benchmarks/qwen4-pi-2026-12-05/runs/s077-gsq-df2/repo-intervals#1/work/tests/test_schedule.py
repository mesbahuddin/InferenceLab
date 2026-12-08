import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (4, 4)]), [(2, 4)])

    def test_contained_and_duplicates(self):
        self.assertEqual(merge([(0, 10), (2, 3), (2, 3), (10, 12)]), [(0, 12)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10), [(0, 2), (4, 10)])

    def test_unsorted_and_overlapping_busy(self):
        busy = [(5, 7), (1, 3), (2, 6), (8, 9)]
        self.assertEqual(free_slots(busy, 0, 12), [(0, 1), (7, 8), (9, 12)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(0, 5), (10, 20)], 5, 10), [(5, 10)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 20)], 5, 10), [])

    def test_min_len_filters(self):
        # gaps in [0, 10): (0,1)=1, (2,4)=2, (7,10)=3
        busy = [(1, 2), (4, 7)]
        self.assertEqual(free_slots(busy, 0, 10), [(0, 1), (2, 4), (7, 10)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=2), [(2, 4), (7, 10)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=3), [(7, 10)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 3, 7), [(3, 7)])
        self.assertEqual(free_slots([], 3, 3), [])


if __name__ == "__main__":
    unittest.main()