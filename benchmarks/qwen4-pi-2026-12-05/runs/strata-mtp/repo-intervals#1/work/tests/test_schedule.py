import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 6)]), [(1, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 4), (4, 7)]), [(1, 7)])
        self.assertEqual(merge([(4, 7), (1, 4)]), [(1, 7)])

    def test_disjoint(self):
        self.assertEqual(merge([(5, 6), (1, 2)]), [(1, 2), (5, 6)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(2, 2), (1, 3), (4, 3)]), [(1, 3)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(50, 60)], 0, 30), [(0, 30)])

    def test_busy_extending_edges(self):
        self.assertEqual(free_slots([(-10, 5), (25, 40)], 0, 30), [(5, 25)])

    def test_overlapping_and_unsorted(self):
        self.assertEqual(free_slots([(15, 25), (5, 15), (20, 30)], 0, 30), [(0, 5)])

    def test_gap_between_busy(self):
        self.assertEqual(free_slots([(0, 5), (10, 15)], 0, 20), [(5, 10), (15, 20)])

    def test_min_len(self):
        busy = [(0, 5), (10, 15)]
        self.assertEqual(free_slots(busy, 0, 20, min_len=5), [(5, 10), (15, 20)])
        self.assertEqual(free_slots(busy, 0, 20, min_len=6), [])

    def test_min_len_drops_small(self):
        self.assertEqual(free_slots([(5, 6)], 0, 20, min_len=5), [(0, 5), (6, 20)])
        self.assertEqual(free_slots([(5, 6)], 0, 20, min_len=6), [(6, 20)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 0, 30), [(0, 30)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 10, 10), [])
        self.assertEqual(free_slots([(1, 2)], 20, 10), [])

    def test_busy_inside_window_only(self):
        self.assertEqual(free_slots([(5, 5)], 0, 10), [(0, 10)])  # empty busy interval dropped


if __name__ == "__main__":
    unittest.main()