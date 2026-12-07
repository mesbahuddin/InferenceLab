import io
import subprocess
import sys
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

    def test_negative_value(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=-1.5e-3")
        self.assertAlmostEqual(r.value, -0.0015)

    def test_exponent_forms(self):
        cases = {"2E+4": 20000.0, "1e5": 100000.0, "-1.5e-3": -0.0015, "3": 3.0, "2.5": 2.5}
        for text, expected in cases.items():
            r = parse_line(f"2026-12-05T10:00:00Z sensor=s value={text}")
            self.assertEqual(r.value, expected, text)

    def test_bad_lines_raise(self):
        with self.assertRaises(ValueError):
            parse_line("garbage")

    def test_p95_ranks(self):
        for n, expected_rank in [(1, 1), (19, 19), (20, 19), (21, 20), (100, 95)]:
            rs = [type("R", (), {"sensor": "a", "value": float(v)})() for v in range(1, n + 1)]
            self.assertEqual(summary(rs)["a"]["p95"], float(expected_rank), f"n={n}")

    def test_parse_lines_skips(self):
        lines = [
            "2026-12-05T10:00:00Z sensor=a value=1.0",
            "",                      # blank: skipped, not counted
            "   ",                   # whitespace-only: skipped, not counted
            "garbage line",
            "2026-12-05T10:00:00Z sensor=b value=oops",
            "2026-12-05T10:00:00Z sensor=c value=2.0",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(skipped, 2)
        self.assertEqual([r.sensor for r in records], ["a", "c"])

    def test_cli_prints_skipped_last(self):
        with open("tmp_telemetry_input.txt", "w", encoding="utf-8") as f:
            f.write("2026-12-05T10:00:00Z sensor=a value=1.0\n\nbad line\n")
        proc = subprocess.run(
            [sys.executable, "-m", "telemetry.cli", "tmp_telemetry_input.txt"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines_out = proc.stdout.strip().splitlines()
        self.assertEqual(lines_out[-1], "skipped 1")


if __name__ == "__main__":
    unittest.main()
