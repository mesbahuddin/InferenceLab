import unittest
from schedule import merge, free_slots


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(3, 8), (1, 5), (9, 10)]), [(1, 8), (9, 10)])

    def test_touching_intervals_merged(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_empty_intervals_dropped(self):
        self.assertEqual(merge([(5, 5), (1, 3), (2, 2)]), [(1, 3)])

    def test_empty_input(self):
        self.assertEqual(merge([]), [])

    def test_nested_intervals(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 5)]), [(1, 10)])

    def test_list_inputs_return_tuples(self):
        result = merge([[1, 5], [3, 8]])
        self.assertEqual(result, [(1, 8)])
        for item in result:
            self.assertIsInstance(item, tuple)


class TestFreeSlots(unittest.TestCase):
    def test_example_overlap(self):
        self.assertEqual(
            free_slots([(5, 7), (1, 3), (2, 4)], 0, 10),
            [(0, 1), (4, 5), (7, 10)],
        )

    def test_busy_outside_window(self):
        self.assertEqual(free_slots([(-5, 2), (8, 20)], 0, 10), [(2, 8)])

    def test_no_busy(self):
        self.assertEqual(free_slots([], 0, 10), [(0, 10)])

    def test_fully_covered(self):
        self.assertEqual(free_slots([(0, 10)], 0, 10), [])

    def test_min_len(self):
        self.assertEqual(
            free_slots([(2, 3), (5, 9)], 0, 10, min_len=2), [(0, 2), (3, 5)]
        )

    def test_busy_entirely_outside_window(self):
        self.assertEqual(
            free_slots([(20, 30), (-10, -5)], 0, 10), [(0, 10)]
        )

    def test_touching_busy_intervals(self):
        self.assertEqual(
            free_slots([(0, 3), (3, 6), (6, 10)], 0, 10), []
        )

    def test_min_len_equal_to_gap_length_kept(self):
        self.assertEqual(
            free_slots([(3, 6)], 0, 10, min_len=3), [(0, 3), (6, 10)]
        )

    def test_start_ge_end_window(self):
        self.assertEqual(free_slots([(1, 2)], 5, 5), [])
        self.assertEqual(free_slots([(1, 2)], 5, 1), [])

    def test_no_zero_length_gaps(self):
        self.assertEqual(free_slots([(0, 4)], 0, 10, min_len=0), [(4, 10)])


if __name__ == "__main__":
    unittest.main()
