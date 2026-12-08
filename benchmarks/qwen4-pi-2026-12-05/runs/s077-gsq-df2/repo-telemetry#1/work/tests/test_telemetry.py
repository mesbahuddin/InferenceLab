import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_parse_negative_and_exponent(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 20000.0)
        self.assertEqual(parse_line("t sensor=a value=-2").value, -2.0)
        self.assertEqual(parse_line("t sensor=a value=+.5").value, 0.5)

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))

    def test_p95_nearest_rank(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)  # ceil(0.95*20)=19th smallest
        rs20 = [parse_line("t sensor=a value=1") for _ in range(20)]
        self.assertEqual(summary(rs20)["a"]["p95"], 1.0)
        rs1 = [parse_line("t sensor=a value=7")]
        self.assertEqual(summary(rs1)["a"]["p95"], 7.0)

    def test_parse_lines_skips_bad(self):
        lines = [
            "t sensor=a value=1",
            "",
            "   ",
            "garbage line",
            "t sensor=a value=oops",
            "t sensor=b value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "b"])
        self.assertEqual(skipped, 2)


if __name__ == "__main__":
    unittest.main()
