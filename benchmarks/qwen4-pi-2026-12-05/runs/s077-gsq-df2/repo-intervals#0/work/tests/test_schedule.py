import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12), (0, 2)]), [(0, 8), (10, 12)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 8)]), [(1, 8)])
        self.assertEqual(merge([(5, 8), (1, 5)]), [(1, 8)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 1), (0, 3)]), [(0, 3)])

    def test_all_empty(self):
        self.assertEqual(merge([(3, 3), (4, 4)]), [])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_unsorted_overlapping_busy(self):
        self.assertEqual(free_slots([(15, 25), (5, 15), (30, 40)], 0, 40),
                         [(0, 5), (25, 30)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-10, 5), (20, 50)], 0, 30), [(5, 20)])
        self.assertEqual(free_slots([(-50, -10)], 0, 20), [(0, 20)])
        self.assertEqual(free_slots([(40, 60)], 0, 30), [(0, 30)])

    def test_min_len(self):
        busy = [(10, 20)]
        self.assertEqual(free_slots(busy, 0, 50, min_len=5), [(0, 10), (20, 50)])
        self.assertEqual(free_slots(busy, 0, 22, min_len=5), [(0, 10)])
        self.assertEqual(free_slots(busy, 0, 11, min_len=5), [(0, 10)])
        self.assertEqual(free_slots(busy, 0, 10, min_len=5), [(0, 10)])
        self.assertEqual(free_slots([(0, 10)], 0, 13, min_len=5), [])
        self.assertEqual(free_slots([(0, 10)], 0, 15, min_len=5), [(10, 15)])
        self.assertEqual(free_slots(busy, 0, 25, min_len=5), [(0, 10), (20, 25)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(0, 10)], 5, 5), [])
        self.assertEqual(free_slots([(0, 10)], 10, 5), [])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 3, 8), [(3, 8)])

    def test_touching_busy_no_gap(self):
        self.assertEqual(free_slots([(0, 10), (10, 20)], 0, 20), [])

    def test_busy_fully_covers_window(self):
        self.assertEqual(free_slots([(-10, 100)], 0, 50), [])


if __name__ == "__main__":
    unittest.main()