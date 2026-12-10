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
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3")
        self.assertEqual(r.value, -1.5e-3)
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=2E+4")
        self.assertEqual(r.value, 20000.0)

    def test_p95_nearest_rank(self):
        from telemetry.stats import summary
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        s = summary(rs)["a"]
        # ceil(0.95 * 20) = 19 -> 19th smallest = 19
        self.assertEqual(s["p95"], 19.0)

    def test_parse_lines_skips(self):
        from telemetry.parse import parse_lines
        records, skipped = parse_lines([
            "2026-12-05T10:00:00Z sensor=a value=1",
            "",
            "   ",
            "garbage line",
            "2026-12-05T10:00:00Z sensor=a value=2",
        ])
        self.assertEqual([r.value for r in records], [1.0, 2.0])
        self.assertEqual(skipped, 1)
