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

    def test_parse_negative(self):
        r = parse_line("t sensor=a value=-1.5")
        self.assertEqual(r.value, -1.5)

    def test_parse_exponent(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 2e4)

    def test_parse_bad_line_still_raises(self):
        with self.assertRaises(ValueError):
            parse_line("t sensor=a value=abc")

    def test_summary_p95_nearest_rank(self):
        # n=20 -> ceil(0.95*20)=19 -> 19th smallest is 19.0
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        # n=1 -> ceil(0.95)=1 -> the only value
        rs = [parse_line("t sensor=a value=7")]
        self.assertEqual(summary(rs)["a"]["p95"], 7.0)

    def test_parse_lines_skips(self):
        lines = [
            "t sensor=a value=1",
            "",           # blank: ignored, not counted
            "   ",        # blank: ignored, not counted
            "garbage",    # bad: skipped
            "t sensor=b value=oops",  # bad: skipped
            "t sensor=c value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "c"])
        self.assertEqual(skipped, 2)


if __name__ == "__main__":
    unittest.main()
