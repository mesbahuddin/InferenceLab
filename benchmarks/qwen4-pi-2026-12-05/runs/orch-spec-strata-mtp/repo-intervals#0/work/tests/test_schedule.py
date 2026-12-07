import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(5, 9), (1, 3), (8, 12)]), [(1, 3), (5, 12)])

    def test_touching_intervals_merged(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(1, 3), (3, 3), (3, 5)]), [(1, 5)])

    def test_empty_interval_does_not_bridge(self):
        self.assertEqual(merge([(1, 2), (4, 6), (2, 4)]), [(1, 6)])
        # empty interval strictly between disjoint intervals must not join them
        self.assertEqual(merge([(0, 2), (5, 5), (7, 9)]), [(0, 2), (7, 9)])

    def test_nested_intervals(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 8)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])
        self.assertEqual(merge([(3, 3), (2, 2)]), [])

    def test_input_not_mutated(self):
        data = [(5, 9), (1, 3)]
        data_copy = list(data)
        merge(data)
        self.assertEqual(data, data_copy)

    def test_accepts_lists(self):
        self.assertEqual(merge([[5, 9], [1, 3], [3, 5]]), [(1, 9)])

    def test_returns_tuples(self):
        result = merge([[1, 2]])
        self.assertEqual(result, [(1, 2)])
        self.assertIsInstance(result[0], tuple)


class TestFreeSlots(unittest.TestCase):
    def test_example_simple(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10), [(0, 2), (4, 10)])

    def test_example_no_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_example_busy_inside(self):
        self.assertEqual(free_slots([(-5, 3), (8, 20)], 0, 10), [(3, 8)])

    def test_example_busy_covers_window(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_example_min_len(self):
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=3), [(4, 10)])

    def test_busy_entirely_outside_window(self):
        self.assertEqual(free_slots([(20, 30), (-10, -5)], 0, 10), [(0, 10)])

    def test_unsorted_overlapping_busy(self):
        self.assertEqual(free_slots([(6, 9), (2, 7), (8, 12)], 0, 12), [(0, 2)])

    def test_touching_busy_merged(self):
        self.assertEqual(free_slots([(1, 3), (3, 5)], 0, 10), [(0, 1), (5, 10)])

    def test_empty_busy_intervals_ignored(self):
        self.assertEqual(free_slots([(2, 2), (4, 5), (5, 5)], 0, 10), [(0, 4), (5, 10)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(2, 4)], 5, 5), [])
        self.assertEqual(free_slots([(2, 4)], 5, 1), [])

    def test_min_len_boundary(self):
        # gap (4, 10) is exactly 6 long: kept with min_len=6, dropped with min_len=7
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=6), [(4, 10)])
        self.assertEqual(free_slots([(2, 4)], 0, 10, min_len=7), [])
        # min_len=0 still never yields zero-length gaps (touching busy covers window)
        self.assertEqual(free_slots([(0, 5), (5, 10)], 0, 10, min_len=0), [])
        self.assertEqual(free_slots([(1, 5)], 0, 10, min_len=0), [(0, 1), (5, 10)])
        self.assertEqual(free_slots([(1, 5)], 0, 6, min_len=0), [(0, 1), (5, 6)])

    def test_window_boundary_clipping(self):
        self.assertEqual(free_slots([(10, 15)], 0, 10), [(0, 10)])
        self.assertEqual(free_slots([(0, 2), (8, 20)], 0, 10), [(2, 8)])


if __name__ == "__main__":
    unittest.main()