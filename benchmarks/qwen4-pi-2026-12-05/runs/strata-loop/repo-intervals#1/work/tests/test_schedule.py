import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_contained_and_duplicates(self):
        self.assertEqual(merge([(1, 10), (2, 3), (1, 10)]), [(1, 10)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (4, 4)]), [(2, 4)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_basic_gaps(self):
        busy = [(10, 20), (30, 40)]
        self.assertEqual(free_slots(busy, 0, 60), [(0, 10), (20, 30), (40, 60)])

    def test_unsorted_and_overlapping_busy(self):
        busy = [(30, 40), (5, 15), (10, 25)]
        self.assertEqual(free_slots(busy, 0, 60), [(0, 5), (25, 30), (40, 60)])

    def test_busy_outside_window(self):
        busy = [(-10, 5), (50, 70)]
        self.assertEqual(free_slots(busy, 0, 60), [(5, 50)])

    def test_touching_busy_no_gap(self):
        busy = [(0, 10), (10, 20)]
        self.assertEqual(free_slots(busy, 0, 20), [])

    def test_window_inside_busy(self):
        busy = [(0, 100)]
        self.assertEqual(free_slots(busy, 10, 20), [])

    def test_busy_outside_window(self):
        busy = [(100, 110)]
        self.assertEqual(free_slots(busy, 0, 50), [(0, 50)])

    def test_min_len(self):
        busy = [(10, 20), (30, 40)]
        self.assertEqual(free_slots(busy, 0, 60, min_len=11), [(40, 60)])
        self.assertEqual(free_slots(busy, 0, 60, min_len=20), [(40, 60)])

    def test_min_len_drops_all(self):
        self.assertEqual(free_slots([(0, 5)], 0, 10, min_len=10), [])


if __name__ == "__main__":
    unittest.main()