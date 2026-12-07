import contextlib
import io
import tempfile
import unittest
from telemetry import cli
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


    def test_parse_line_numbers(self):
        for text, expected in (("-1.5e-3", -0.0015), ("2E+4", 20000.0), ("-7", -7.0),
                               ("+3", 3.0), (".5", 0.5), ("21.5", 21.5)):
            r = parse_line(f"t sensor=a value={text}")
            self.assertEqual(r.value, expected, text)

    def test_parse_line_rejects_bad_values(self):
        for bad in ("t sensor=a value=abc", "t sensor=a value=1.2.3", "t sensor=a value=-",
                    "t sensor=a value=e5"):
            with self.assertRaises(ValueError, msg=bad):
                parse_line(bad)

    def test_summary_p95(self):
        def p95(values):
            rs = [parse_line(f"t sensor=a value={v}") for v in values]
            return summary(rs)["a"]["p95"]

        self.assertEqual(p95(range(1, 21)), 19)
        self.assertEqual(p95(range(1, 101)), 95)
        self.assertEqual(p95(range(1, 11)), 10)
        self.assertEqual(p95([5]), 5)

    def test_parse_lines_skips(self):
        lines = ["t sensor=a value=1", "", "   ", "garbage", "t sensor=a value=x",
                 "t sensor=b value=-2e1"]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 2)
        self.assertEqual({r.sensor for r in records}, {"a", "b"})

    def test_cli_main(self):
        content = ("t sensor=a value=1\n"
                   "t sensor=a value=3\n"
                   "\n"
                   "not a line\n")
        with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(path)
        out = buf.getvalue().splitlines()
        self.assertEqual(out[-1], "skipped 1")
        self.assertTrue(any(line.startswith("a: ") for line in out))


if __name__ == "__main__":
    unittest.main()
