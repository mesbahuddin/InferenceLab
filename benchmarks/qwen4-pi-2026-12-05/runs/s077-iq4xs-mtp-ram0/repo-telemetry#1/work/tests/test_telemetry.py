import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary
from telemetry.cli import main
import io
import contextlib
import tempfile
import os


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))

    def test_parse_negatives_and_exponents(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -1.5e-3)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 2e4)
        self.assertEqual(parse_line("t sensor=a value=-2").value, -2.0)

    def test_p95_nearest_rank(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)]
        self.assertEqual(summary(rs)["a"]["p95"], 10.0)
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3, 4)]
        # ceil(0.95 * 4) = 4th smallest = 4
        self.assertEqual(summary(rs)["a"]["p95"], 4.0)

    def test_parse_lines_skips_bad(self):
        records, skipped = parse_lines([
            "t sensor=a value=1",
            "",
            "   ",
            "garbage",
            "t sensor=a value=abc",
            "t sensor=b value=2",
        ])
        self.assertEqual(skipped, 2)
        self.assertEqual([(r.sensor, r.value) for r in records], [("a", 1.0), ("b", 2.0)])

    def test_cli_prints_skipped(self):
        with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as f:
            f.write("t sensor=a value=1\nbad line\n\nt sensor=a value=3\n")
            path = f.name
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main(path)
            lines = out.getvalue().strip().splitlines()
            self.assertEqual(lines[-1], "skipped 1")
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
