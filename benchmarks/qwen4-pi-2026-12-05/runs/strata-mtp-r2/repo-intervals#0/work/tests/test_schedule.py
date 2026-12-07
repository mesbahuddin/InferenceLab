import unittest
from schedule import merge


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])


if __name__ == "__main__":
    unittest.main()
