import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 3), (4, 4), (0, 7)]), [(0, 7)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(0, 5)], 0, 10), [(5, 10)])

    def test_gap_between(self):
        self.assertEqual(free_slots([(0, 2), (4, 10)], 0, 10), [(2, 4)])

    def test_touching_busy_no_gap(self):
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 10), [])

    def test_unsorted_and_overlapping(self):
        self.assertEqual(
            free_slots([(6, 8), (2, 6), (2, 4)], 0, 10), [(0, 2), (8, 10)]
        )

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 3), (7, 20)], 0, 10), [(3, 7)])

    def test_min_len(self):
        busy = [(0, 2), (3, 10)]
        self.assertEqual(free_slots(busy, 0, 10, min_len=1), [(2, 3)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=2), [])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 1, 5), [(1, 5)])

    def test_invalid_window(self):
        self.assertEqual(free_slots([(0, 2)], 5, 5), [])
        self.assertEqual(free_slots([(0, 2)], 5, 1), [])


if __name__ == "__main__":
    unittest.main()
