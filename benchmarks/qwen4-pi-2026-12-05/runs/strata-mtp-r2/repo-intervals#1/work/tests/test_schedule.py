import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5), (10, 12)]), [(1, 8), (10, 12)])

    def test_touching(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_empty_dropped(self):
        self.assertEqual(merge([(5, 5), (2, 4), (4, 6)]), [(2, 6)])

    def test_contained(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_all_empty(self):
        self.assertEqual(merge([(3, 3), (5, 1)]), [])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_simple_gap(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])

    def test_unsorted_overlapping_busy(self):
        self.assertEqual(free_slots([(30, 40), (10, 25), (20, 30)], 0, 50),
                         [(0, 10), (40, 50)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-10, 5), (60, 70)], 0, 50), [(5, 50)])
        self.assertEqual(free_slots([(0, 5), (45, 100)], 0, 50), [(5, 45)])

    def test_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 100)], 10, 20), [])

    def test_window_outside_busy(self):
        self.assertEqual(free_slots([(0, 5)], 10, 20), [(10, 20)])

    def test_min_len(self):
        busy = [(5, 10), (15, 20)]
        self.assertEqual(free_slots(busy, 0, 30), [(0, 5), (10, 15), (20, 30)])
        self.assertEqual(free_slots(busy, 0, 30, min_len=6), [(20, 30)])
        self.assertEqual(free_slots(busy, 0, 30, min_len=11), [])

    def test_touching_busy_merged(self):
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 15), [(10, 15)])

    def test_empty_busy(self):
        self.assertEqual(free_slots([], 3, 7), [(3, 7)])

    def test_result_sorted(self):
        result = free_slots([(25, 30), (5, 10)], 0, 40)
        self.assertEqual(result, [(0, 5), (10, 25), (30, 40)])
        self.assertEqual(result, sorted(result))


if __name__ == "__main__":
    unittest.main()