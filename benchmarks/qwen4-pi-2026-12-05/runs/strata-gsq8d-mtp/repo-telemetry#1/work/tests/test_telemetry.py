import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_parse_negative_and_exponent(self):
        r = parse_line("t sensor=a value=-1.5e-3")
        self.assertAlmostEqual(r.value, -1.5e-3)
        r = parse_line("t sensor=a value=2E+4")
        self.assertAlmostEqual(r.value, 2e4)
        r = parse_line("t sensor=a value=-2.5")
        self.assertAlmostEqual(r.value, -2.5)

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))

    def test_p95_nearest_rank(self):
        # n=20: ceil(0.95*20)=19 -> 19th smallest (1-based)
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        # n=1: ceil(0.95)=1 -> the only value
        rs = [parse_line("t sensor=a value=5")]
        self.assertEqual(summary(rs)["a"]["p95"], 5.0)
        # n=4: ceil(0.95*4)=4 -> largest
        rs = [parse_line(f"t sensor=a value={v}") for v in (3, 1, 4, 2)]
        self.assertEqual(summary(rs)["a"]["p95"], 4.0)

    def test_parse_lines_skips(self):
        lines = [
            "t sensor=a value=1",
            "",                      # blank, not counted
            "garbage line",          # bad, counted as skipped
            "   ",                   # blank, not counted
            "t sensor=b value=2",
            "t sensor=c value=notanumber",  # bad, counted
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "b"])
        self.assertEqual(skipped, 2)

    def test_parse_lines_all_good(self):
        lines = ["t sensor=a value=1", "t sensor=a value=2"]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 0)


if __name__ == "__main__":
    unittest.main()