import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 4)]), [(1, 4), (5, 9)])

    def test_touching(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_touching_unsorted(self):
        self.assertEqual(merge([(3, 5), (1, 3)]), [(1, 5)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (4, 6)]), [(2, 6)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_all_empty(self):
        self.assertEqual(merge([(3, 3), (5, 2)]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 5, 10), [(5, 10)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 100)], 10, 20), [])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-50, -10), (100, 200)], 0, 30), [(0, 30)])

    def test_busy_extending_into_window(self):
        self.assertEqual(free_slots([(-10, 5), (15, 100)], 0, 30), [(5, 15)])

    def test_unsorted_and_overlapping(self):
        self.assertEqual(free_slots([(15, 20), (0, 5), (8, 12)], 0, 30),
                         [(5, 8), (12, 15), (20, 30)])

    def test_touching_busy_merged(self):
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 30), [(10, 30)])

    def test_min_len_filters(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30, min_len=15), [])
        self.assertEqual(free_slots([(10, 20)], 0, 30, min_len=10), [(0, 10), (20, 30)])
        self.assertEqual(free_slots([(10, 20)], 0, 30, min_len=5), [(0, 10), (20, 30)])
        self.assertEqual(free_slots([(10, 20)], 0, 30, min_len=21), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 10, 10), [])
        self.assertEqual(free_slots([(1, 2)], 20, 10), [])

    def test_empty_busy_intervals_ignored(self):
        self.assertEqual(free_slots([(5, 5)], 0, 10), [(0, 10)])

    def test_gap_exactly_window(self):
        self.assertEqual(free_slots([(0, 5)], 5, 10), [(5, 10)])


if __name__ == "__main__":
    unittest.main()