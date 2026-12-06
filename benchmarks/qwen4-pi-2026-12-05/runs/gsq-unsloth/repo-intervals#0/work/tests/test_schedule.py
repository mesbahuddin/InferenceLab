import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(5, 9), (1, 3), (2, 6)]), [(1, 9)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 8)]), [(1, 8)])
        self.assertEqual(merge([(5, 8), (1, 5)]), [(1, 8)])

    def test_touching_chain(self):
        self.assertEqual(merge([(3, 6), (6, 9), (9, 12)]), [(3, 12)])

    def test_drops_empty(self):
        self.assertEqual(merge([(5, 5), (4, 2), (1, 3)]), [(1, 3)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_disjoint(self):
        self.assertEqual(merge([(4, 5), (1, 2)]), [(1, 2), (4, 5)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10), [(0, 2), (4, 10)])

    def test_unsorted_and_overlapping(self):
        busy = [(5, 7), (1, 3), (6, 8), (2, 5)]
        self.assertEqual(free_slots(busy, 0, 10), [(0, 1), (8, 10)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(50, 60), (-10, -1)], 0, 20), [(0, 20)])
        self.assertEqual(free_slots([(-10, 3), (7, 50)], 0, 20), [(3, 7)])

    def test_busy_covers_whole_window(self):
        self.assertEqual(free_slots([(0, 20)], 0, 20), [])
        self.assertEqual(free_slots([(-5, 25)], 0, 20), [])

    def test_window_inside_busy(self):
        self.assertEqual(free_slots([(0, 20)], 5, 10), [])

    def test_min_len(self):
        busy = [(2, 4)]
        self.assertEqual(free_slots(busy, 0, 10, 3), [(4, 10)])
        self.assertEqual(free_slots(busy, 0, 10, 5), [(4, 10)])
        self.assertEqual(free_slots(busy, 0, 5, 3), [])
        self.assertEqual(free_slots(busy, 0, 7, 3), [(4, 7)])

    def test_min_len_edge(self):
        # gap of exactly min_len is kept; shorter ones dropped
        self.assertEqual(free_slots([(1, 4)], 0, 5, 1), [(0, 1), (4, 5)])
        self.assertEqual(free_slots([(1, 4)], 0, 5, 4), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 5)], 5, 5), [])
        self.assertEqual(free_slots([(1, 5)], 7, 3), [])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 2, 8), [(2, 8)])

    def test_empty_busy_intervals(self):
        self.assertEqual(free_slots([(3, 3), (5, 2)], 0, 10), [(0, 10)])


if __name__ == "__main__":
    unittest.main()