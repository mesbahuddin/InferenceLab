import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted(self):
        self.assertEqual(merge([(3, 8), (1, 5)]), [(1, 8)])

    def test_touching_merged(self):
        self.assertEqual(merge([(1, 5), (5, 9)]), [(1, 9)])

    def test_disjoint_sorted(self):
        self.assertEqual(merge([(1, 2), (4, 5)]), [(1, 2), (4, 5)])

    def test_drops_empty(self):
        self.assertEqual(merge([(2, 2), (1, 3), (5, 4)]), [(1, 3)])

    def test_containment(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])


class TestFreeSlots(unittest.TestCase):
    def test_gap_inside(self):
        self.assertEqual(free_slots([(0, 2), (4, 6)], 0, 10), [(2, 4), (6, 10)])

    def test_busy_unsorted_and_overlapping(self):
        self.assertEqual(free_slots([(4, 6), (0, 2), (2, 3)], 0, 10), [(3, 4), (6, 10)])

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 1), (8, 20)], 0, 10), [(1, 8)])
        self.assertEqual(free_slots([(-5, 100)], 0, 10), [])

    def test_window_covered(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_min_len(self):
        self.assertEqual(
            free_slots([(0, 2), (4, 6)], 0, 10, min_len=3), [(6, 10)]
        )
        self.assertEqual(
            free_slots([(0, 2), (4, 6)], 0, 10, min_len=2), [(2, 4), (6, 10)]
        )

    def test_busy_touching_merged(self):
        # touching intervals merge, so no zero-length gap between them
        self.assertEqual(free_slots([(0, 2), (2, 4)], 0, 10), [(4, 10)])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 5, 15), [(5, 15)])

    def test_empty_window(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])

    def test_busy_inside_window_only_partial(self):
        self.assertEqual(free_slots([(3, 4)], 0, 10), [(0, 3), (4, 10)])


if __name__ == "__main__":
    unittest.main()