import unittest
from telemetry.parse import parse_line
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
    def test_parse_negatives_and_exponents(self):
        self.assertEqual(parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("2026-12-05T10:00:00Z sensor=temp1 value=2E+4").value, 2e4)

    def test_summary_p95_nearest_rank(self):
        # 20 values 1..20: ceil(0.95*20)=19 -> 19th smallest = 19
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)

    def test_parse_lines_skips_bad_lines(self):
        lines = ["2026-12-05T10:00:00Z sensor=temp1 value=21.5", "", "garbage", "  ", "t sensor=temp1 value=2e+2"]
        records, skipped = self.import_parse()(lines)
        self.assertEqual([r.value for r in records], [21.5, 200.0])
        self.assertEqual(skipped, 1)

    def import_parse(self):
        from telemetry.parse import parse_lines
        return parse_lines
