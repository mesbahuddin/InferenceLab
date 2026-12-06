import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_parse_negative_and_exponent(self):
        for line, val in [
            ("t sensor=a value=-1.5", -1.5),
            ("t sensor=a value=-1.5e-3", -1.5e-3),
            ("t sensor=a value=2E+4", 2e4),
            ("t sensor=a value=+3", 3.0),
            ("t sensor=a value=5", 5.0),
            ("t sensor=a value=5.", 5.0),
        ]:
            self.assertEqual(parse_line(line).value, val, line)

    def test_parse_rejects_garbage(self):
        for line in ("t sensor=a value=abc", "t sensor=a", "", "   "):
            with self.assertRaises(ValueError):
                parse_line(line)

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))

    def test_summary_p95_nearest_rank(self):
        # ceil(0.95 * 20) = 19 -> 19th smallest of 1..20 is 19
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        # ceil(0.95 * 10) = 10 -> max of 1..10
        rs = [parse_line(f"t sensor=b value={v}") for v in range(1, 11)]
        self.assertEqual(summary(rs)["b"]["p95"], 10.0)
        # single value
        rs = [parse_line("t sensor=c value=7")]
        self.assertEqual(summary(rs)["c"]["p95"], 7.0)

    def test_parse_lines_skips_bad(self):
        lines = [
            "t sensor=a value=1\n",
            "\n",
            "   \n",
            "garbage line\n",
            "t sensor=a value=oops\n",
            "t sensor=b value=2\n",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(skipped, 2)
        self.assertEqual([(r.sensor, r.value) for r in records], [("a", 1.0), ("b", 2.0)])


if __name__ == "__main__":
    unittest.main()
