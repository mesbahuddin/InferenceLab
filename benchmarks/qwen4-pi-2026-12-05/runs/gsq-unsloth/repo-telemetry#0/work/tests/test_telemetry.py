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

    # --- Issue 1: parse_line must accept negatives and exponents ---

    def test_parse_negative_value(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5")
        self.assertEqual(r.value, -1.5)

    def test_parse_exponent_lowercase(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3")
        self.assertAlmostEqual(r.value, -1.5e-3)

    def test_parse_exponent_uppercase(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=2E+4")
        self.assertAlmostEqual(r.value, 2E+4)

    def test_parse_negative_exponent(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=3.5e-2")
        self.assertAlmostEqual(r.value, 3.5e-2)

    def test_parse_leading_dot(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=.5")
        self.assertEqual(r.value, 0.5)

    def test_parse_rejects_bad_line(self):
        with self.assertRaises(ValueError):
            parse_line("2026-12-05T10:00:00Z sensor=temp1 value=abc")

    # --- Issue 2: p95 must be nearest-rank ceil(0.95*n)-th smallest (1-based) ---

    def test_p95_small(self):
        # n=3, ceil(0.95*3)=3 → 3rd smallest of [1,2,3] = 3
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        self.assertEqual(summary(rs)["a"]["p95"], 3.0)

    def test_p95_twenty(self):
        # n=20, ceil(0.95*20)=19 → 19th smallest of 1..20 = 19
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)

    def test_p95_hundred(self):
        # n=100, ceil(0.95*100)=95 → 95th smallest of 1..100 = 95
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 101)]
        self.assertEqual(summary(rs)["a"]["p95"], 95.0)

    def test_p95_single(self):
        # n=1, ceil(0.95*1)=1 → 1st smallest of [5] = 5
        rs = [parse_line("t sensor=a value=5")]
        self.assertEqual(summary(rs)["a"]["p95"], 5.0)

    # --- Issue 3: parse_lines skips bad lines, returns (records, skipped) ---

    def test_parse_lines_skips_bad(self):
        lines = [
            "2026-12-05T10:00:00Z sensor=a value=1",
            "this is garbage",
            "2026-12-05T10:00:00Z sensor=b value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 1)

    def test_parse_lines_skips_blank_not_counted(self):
        lines = [
            "",
            "   ",
            "2026-12-05T10:00:00Z sensor=a value=1",
            "",
            "garbage line",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 1)

    def test_parse_lines_all_good(self):
        lines = [
            "2026-12-05T10:00:00Z sensor=a value=1",
            "2026-12-05T10:00:00Z sensor=b value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 0)

    def test_parse_lines_returns_tuple(self):
        lines = ["2026-12-05T10:00:00Z sensor=a value=1"]
        result = parse_lines(lines)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()
