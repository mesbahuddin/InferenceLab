import io
import os
import subprocess
import sys
import tempfile
import unittest

from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestParseFloats(unittest.TestCase):
    def test_negative(self):
        self.assertEqual(parse_line("t sensor=a value=-7").value, -7.0)

    def test_exponent(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 20000.0)

    def test_signed_and_leading_dot(self):
        self.assertEqual(parse_line("t sensor=a value=+3.0").value, 3.0)
        self.assertEqual(parse_line("t sensor=a value=.5").value, 0.5)

    def test_rejected_values(self):
        for bad in ("value=abc", "value=1.2.3", "value=nan", "value=inf",
                    "value=", "value=1e", "t sensor=a"):
            with self.assertRaises(ValueError):
                parse_line(f"2026-01-01T00:00:00Z sensor=a {bad}")


class TestP95(unittest.TestCase):
    def _values(self, values):
        rs = [type("R", (), {"sensor": "a", "value": float(v)})() for v in values]
        return summary(rs)["a"]["p95"]

    def test_n1(self):
        self.assertEqual(self._values([42]), 42.0)

    def test_n20(self):
        self.assertEqual(self._values(range(1, 21)), 19.0)

    def test_n21(self):
        self.assertEqual(self._values(range(1, 22)), 20.0)

    def test_n100(self):
        self.assertEqual(self._values(range(1, 101)), 95.0)


class TestParseLines(unittest.TestCase):
    def test_records_and_skipped(self):
        lines = [
            "t sensor=a value=1.0",
            "",
            "   ",
            "t sensor=b value=abc",
            "t sensor=a value=2.0",
            "garbage line",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([(r.sensor, r.value) for r in records],
                         [("a", 1.0), ("a", 2.0)])
        self.assertEqual(skipped, 2)


class TestCLI(unittest.TestCase):
    def test_cli_prints_skipped_last(self):
        with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False,
                                         encoding="utf-8") as f:
            f.write("t sensor=a value=1.0\n"
                    "\n"
                    "t sensor=b value=bad\n"
                    "t sensor=a value=3.0\n")
            path = f.name
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "telemetry.cli", path],
                capture_output=True, text=True, check=True,
                cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        finally:
            os.unlink(path)
        lines = proc.stdout.strip().splitlines()
        self.assertTrue(lines[-1].startswith("skipped "))
        self.assertEqual(lines[-1], "skipped 1")


if __name__ == "__main__":
    unittest.main()