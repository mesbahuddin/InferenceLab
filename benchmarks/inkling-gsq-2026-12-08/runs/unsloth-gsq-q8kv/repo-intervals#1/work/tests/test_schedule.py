import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 2), (2, 4), (3, 6)]), [(1, 6)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(2, 2), (4, 2), (1, 3)]), [(1, 3)])

    def test_sorted_output(self):
        self.assertEqual(merge([(5, 7), (1, 2)]), [(1, 2), (5, 7)])


class TestFreeSlots(unittest.TestCase):
    def test_no_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_gaps(self):
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10),
                         [(0, 2), (4, 6), (8, 10)])

    def test_unsorted_overlapping_and_outside(self):
        self.assertEqual(free_slots([(8, 12), (1, 3), (0, 2), (3, 5)], 0, 10),
                         [(5, 8)])

    def test_min_len(self):
        self.assertEqual(free_slots([(2, 4), (6, 8)], 0, 10, min_len=3), [])
        self.assertEqual(free_slots([(0, 3), (7, 10)], 0, 10, min_len=3), [(3, 7)])

    def test_full_coverage(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_bad_window(self):
        self.assertEqual(free_slots([(2, 4)], 5, 5), [])


if __name__ == "__main__":
    unittest.main()
