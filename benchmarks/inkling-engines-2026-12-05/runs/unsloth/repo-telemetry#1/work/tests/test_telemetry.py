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


class TestNewBehavior(unittest.TestCase):
    def test_parse_negative_and_exponent(self):
        self.assertEqual(parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("2026-12-05T10:00:00Z sensor=temp1 value=2E+4").value, 2e4)
        self.assertEqual(parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-3").value, -3.0)

    def test_summary_p95_nearest_rank(self):
        # 20 values 1..20; ceil(0.95*20)=19 -> 19th smallest = 19
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        s = summary(rs)["a"]
        self.assertEqual(s["p95"], 19.0)
        # n=1 -> ceil(0.95)=1 -> smallest
        rs1 = [parse_line("t sensor=a value=5")]
        self.assertEqual(summary(rs1)["a"]["p95"], 5.0)

    def test_parse_lines_skips_bad_lines(self):
        lines = [
            "2026-12-05T10:00:00Z sensor=temp1 value=21.5",
            "",
            "   ",
            "not a valid line",
            "2026-12-05T10:00:01Z sensor=temp1 value=bad",
            "2026-12-05T10:00:02Z sensor=temp2 value=-1.5e-3",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 2)
        self.assertEqual(records[1].value, -1.5e-3)
