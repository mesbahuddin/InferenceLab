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


if __name__ == "__main__":
    unittest.main()


class TestFixes(unittest.TestCase):
    def test_parse_negative_and_exponent(self):
        for val, want in [("-1.5e-3", -0.0015), ("2E+4", 20000.0), ("-2.5", -2.5)]:
            r = parse_line(f"t sensor=b value={val}")
            self.assertEqual(r.value, want)

    def test_p95_nearest_rank(self):
        vals = list(range(1, 21))  # n=20, ceil(0.95*20)=19 -> 19th smallest = 19
        rs = [parse_line(f"t sensor=c value={v}") for v in vals]
        self.assertEqual(summary(rs)["c"]["p95"], 19.0)
        rs2 = [parse_line("t sensor=d value=1")]
        self.assertEqual(summary(rs2)["d"]["p95"], 1.0)

    def test_parse_lines_skips_bad(self):
        lines = [
            "t sensor=a value=1",
            "bad line here",
            "",
            "   ",
            "t sensor=a value=notanumber",
            "t sensor=b value=-2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(skipped, 2)
        self.assertEqual([(r.sensor, r.value) for r in records], [("a", 1.0), ("b", -2.0)])
