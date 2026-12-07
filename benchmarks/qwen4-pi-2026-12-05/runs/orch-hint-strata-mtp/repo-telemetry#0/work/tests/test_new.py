import io
import unittest
from contextlib import redirect_stdout

from telemetry.cli import main
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary


class TestParseValues(unittest.TestCase):
    def test_negative(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5").value, -1.5)
        self.assertEqual(parse_line("t sensor=a value=-3").value, -3.0)

    def test_exponent(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 2e4)

    def test_plain_int_decimal(self):
        self.assertEqual(parse_line("t sensor=a value=42").value, 42.0)
        self.assertEqual(parse_line("t sensor=a value=21.5").value, 21.5)

    def test_bad_line_raises(self):
        with self.assertRaises(ValueError):
            parse_line("t sensor=a value=abc")


class TestP95(unittest.TestCase):
    def p95(self, n):
        rs = [parse_line(f"t sensor=a value={i}") for i in range(1, n + 1)]
        return summary(rs)["a"]["p95"]

    def test_n1(self):
        self.assertEqual(self.p95(1), 1.0)

    def test_n10(self):
        self.assertEqual(self.p95(10), 10.0)

    def test_n20(self):
        self.assertEqual(self.p95(20), 19.0)

    def test_n21(self):
        self.assertEqual(self.p95(21), 20.0)

    def test_n100(self):
        self.assertEqual(self.p95(100), 95.0)


class TestParseLines(unittest.TestCase):
    def test_skip_and_count(self):
        lines = [
            "t sensor=a value=1",
            "   ",
            "",
            "t sensor=a value=bad",
            "garbage line here",
            "t sensor=a value=3",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 2)

    def test_all_good(self):
        records, skipped = parse_lines(["t sensor=a value=1", "  "])
        self.assertEqual((len(records), skipped), (1, 0))


class TestCLI(unittest.TestCase):
    def test_cli_prints_skipped_last(self):
        with open("_tmp_telemetry.log", "w", encoding="utf-8") as f:
            f.write("t sensor=a value=1\n\nt sensor=a value=oops\nt sensor=a value=3\n")
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                main("_tmp_telemetry.log")
        finally:
            import os
            os.remove("_tmp_telemetry.log")
        lines = buf.getvalue().strip().splitlines()
        self.assertEqual(lines[-1], "skipped 1")
        self.assertTrue(lines[0].startswith("a:"))


if __name__ == "__main__":
    unittest.main()
