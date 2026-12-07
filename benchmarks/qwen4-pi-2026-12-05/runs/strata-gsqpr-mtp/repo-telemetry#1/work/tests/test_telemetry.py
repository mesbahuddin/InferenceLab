import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_parse_negative_and_exponent(self):
        r = parse_line("t sensor=a value=-1.5e-3")
        self.assertEqual(r.value, -1.5e-3)
        r = parse_line("t sensor=a value=2E+4")
        self.assertEqual(r.value, 2e4)
        r = parse_line("t sensor=a value=-3.5")
        self.assertEqual(r.value, -3.5)

    def test_parse_bad_line_raises(self):
        with self.assertRaises(ValueError):
            parse_line("garbage")

    def test_p95_nearest_rank(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        s = summary(rs)["a"]
        # ceil(0.95 * 20) = 19 -> 19th smallest = 19
        self.assertEqual(s["p95"], 19.0)

    def test_p95_small(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (5, 1, 3, 2, 4)]
        s = summary(rs)["a"]
        # ceil(0.95 * 5) = 5 -> max
        self.assertEqual(s["p95"], 5.0)

    def test_parse_lines_skips(self):
        lines = [
            "t sensor=a value=1",
            "",
            "   ",
            "this is not a valid line",
            "t sensor=b value=2",
            "also bad",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "b"])
        self.assertEqual(skipped, 2)

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))


if __name__ == "__main__":
    unittest.main()
