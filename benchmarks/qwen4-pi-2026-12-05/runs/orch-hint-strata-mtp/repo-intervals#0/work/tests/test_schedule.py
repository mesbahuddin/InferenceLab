import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(8, 10), (1, 5), (4, 6)]), [(1, 6), (8, 10)])
        self.assertEqual(merge([(8, 10), (6, 8), (4, 6)]), [(4, 10)])
        self.assertEqual(merge([(6, 7), (1, 2)]), [(1, 2), (6, 7)])

    def test_touching_intervals(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])
        self.assertEqual(merge([(3, 5), (1, 3)]), [(1, 5)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(1, 1), (2, 5), (4, 2)]), [(2, 5)])
        self.assertEqual(merge([(5, 5)]), [])

    def test_nested_intervals(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 8)]), [(1, 10)])

    def test_empty_list(self):
        self.assertEqual(merge([]), [])

    def test_does_not_mutate_input(self):
        data = [(3, 5), (1, 3)]
        merge(data)
        self.assertEqual(data, [(3, 5), (1, 3)])


class TestFreeSlots(unittest.TestCase):
    def test_no_busy_whole_window(self):
        self.assertEqual(free_slots([], 0, 60), [(0, 60)])

    def test_busy_extending_before_and_after_window(self):
        self.assertEqual(free_slots([(-10, 10), (30, 100)], 0, 60), [(10, 30)])

    def test_busy_entirely_outside_window(self):
        self.assertEqual(free_slots([(-20, -5), (70, 90)], 0, 60), [(0, 60)])

    def test_busy_covering_whole_window(self):
        self.assertEqual(free_slots([(0, 60)], 0, 60), [])
        self.assertEqual(free_slots([(-10, 70)], 0, 60), [])

    def test_overlapping_unsorted_busy(self):
        busy = [(40, 50), (10, 30), (20, 40), (55, 58)]
        self.assertEqual(free_slots(busy, 0, 60), [(0, 10), (50, 55), (58, 60)])

    def test_empty_busy_intervals_ignored(self):
        self.assertEqual(free_slots([(10, 10), (30, 20)], 0, 60), [(0, 60)])

    def test_min_len_filtering(self):
        busy = [(10, 20)]
        # gaps: (0, 10) len 10, (20, 60) len 40
        self.assertEqual(free_slots(busy, 0, 60, min_len=10), [(0, 10), (20, 60)])
        # gap exactly == min_len is kept
        self.assertEqual(free_slots(busy, 0, 60, min_len=40), [(20, 60)])
        # only the shorter gap passes
        self.assertEqual(free_slots(busy, 0, 60, min_len=15), [(20, 60)])
        # nothing passes
        self.assertEqual(free_slots(busy, 0, 60, min_len=41), [])

    def test_empty_window(self):
        self.assertEqual(free_slots([(10, 20)], 50, 50), [])
        self.assertEqual(free_slots([(10, 20)], 60, 50), [])


if __name__ == "__main__":
    unittest.main()