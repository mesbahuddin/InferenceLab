import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))

    def test_parse_negative_and_exponent(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3")
        self.assertAlmostEqual(r.value, -0.0015)
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=2E+4")
        self.assertEqual(r.value, 20000.0)
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-2.5")
        self.assertEqual(r.value, -2.5)

    def test_p95_nearest_rank(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        self.assertEqual(summary(rs)["a"]["p95"], 3.0)

    def test_parse_lines_skips(self):
        lines = [
            "t sensor=a value=1",
            "",
            "   ",
            "garbage line",
            "t sensor=b value=oops",
            "t sensor=a value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.value for r in records], [1.0, 2.0])
        self.assertEqual(skipped, 2)


if __name__ == "__main__":
    unittest.main()
