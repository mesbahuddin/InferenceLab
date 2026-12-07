import unittest
import io
import math
import os
import sys
import tempfile
import contextlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary
from telemetry.cli import main


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))


class TestParseValues(unittest.TestCase):
    def test_negative_and_exponent_values(self):
        cases = {
            "-1.5e-3": -1.5e-3,
            "2E+4": 2e4,
            "-7": -7.0,
            ".5": 0.5,
            "+3.2": 3.2,
            "21.5": 21.5,
            "3": 3.0,
        }
        for text, expected in cases.items():
            r = parse_line(f"t sensor=a value={text}")
            self.assertAlmostEqual(r.value, expected)

    def test_trailing_decimal_point(self):
        cases = {
            "1.": 1.0,
            "-2.": -2.0,
            "-2.e3": -2000.0,
            "0.": 0.0,
            "5.75e-1": 0.575,
        }
        for text, expected in cases.items():
            r = parse_line(f"t sensor=a value={text}")
            self.assertAlmostEqual(r.value, expected)

    def test_invalid_values_raise(self):
        for text in ("abc", "1.2.3", "", "nan", "inf", "-inf", "1e", "1.5.", ".", "-", "e5"):
            with self.assertRaises(ValueError):
                parse_line(f"t sensor=a value={text}")

    def test_parse_lines_mixed(self):
        lines = [
            "t sensor=a value=1",
            "",
            "   ",
            "t sensor=a value=bad",
            "t sensor=b value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "b"])
        self.assertEqual(skipped, 1)

    def test_parse_lines_blank_not_counted(self):
        records, skipped = parse_lines(["", "  ", "\t"])
        self.assertEqual(records, [])
        self.assertEqual(skipped, 0)


class TestP95(unittest.TestCase):
    def _p95(self, n):
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, n + 1)]
        return summary(rs)["a"]["p95"]

    def test_p95_ranks(self):
        self.assertEqual(self._p95(1), 1)
        self.assertEqual(self._p95(10), 10)
        self.assertEqual(self._p95(20), 19)
        self.assertEqual(self._p95(100), 95)


class TestCLI(unittest.TestCase):
    def test_cli_ends_with_skipped(self):
        content = "\n".join([
            "t sensor=a value=1",
            "t sensor=a value=bad",
            "",
            "t sensor=b value=2",
        ]) + "\n"
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(path)
            out = buf.getvalue().rstrip("\n").splitlines()
            self.assertEqual(out[-1], "skipped 1")
        finally:
            os.unlink(path)

    def test_cli_skipped_zero(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("t sensor=a value=1\n\n")
            path = f.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(path)
            out = buf.getvalue().rstrip("\n").splitlines()
            self.assertEqual(out[-1], "skipped 0")
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()