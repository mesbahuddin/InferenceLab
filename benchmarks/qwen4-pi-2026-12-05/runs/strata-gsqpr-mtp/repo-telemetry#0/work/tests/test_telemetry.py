import unittest
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary
from telemetry.cli import main
import io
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
        for text, expected in (
            ("t sensor=a value=-1.5", -1.5),
            ("t sensor=a value=-1.5e-3", -1.5e-3),
            ("t sensor=a value=2E+4", 2e4),
            ("t sensor=a value=+3.5", 3.5),
            ("t sensor=a value=.5", 0.5),
            ("t sensor=a value=2.", 2.0),
        ):
            self.assertEqual(parse_line(text).value, expected, text)

    def test_p95_nearest_rank(self):
        # 20 values: ceil(0.95*20)=19 -> 19th smallest
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        # 3 values: ceil(0.95*3)=3 -> max
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        self.assertEqual(summary(rs)["a"]["p95"], 3.0)

    def test_parse_lines_skips(self):
        lines = [
            "t sensor=a value=1",
            "",
            "   ",
            "garbage",
            "t sensor=a value=2",
        ]
        records, skipped = parse_lines(lines)
        self.assertEqual(skipped, 1)
        self.assertEqual([r.value for r in records], [1.0, 2.0])

    def test_cli_prints_skipped(self):
        with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as f:
            f.write("t sensor=a value=1\nbad line\n\n")
            path = f.name
        try:
            buf = io.StringIO()
            import sys
            old = sys.stdout
            sys.stdout = buf
            try:
                main(path)
            finally:
                sys.stdout = old
            self.assertEqual(buf.getvalue().splitlines()[-1], "skipped 1")
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
