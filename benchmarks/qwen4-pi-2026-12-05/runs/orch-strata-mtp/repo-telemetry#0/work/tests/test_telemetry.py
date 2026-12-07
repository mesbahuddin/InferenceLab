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

    def test_parse_line_signed_and_exponents(self):
        self.assertEqual(parse_line("t sensor=a value=-1.5e-3").value, -0.0015)
        self.assertEqual(parse_line("t sensor=a value=2E+4").value, 20000.0)
        self.assertEqual(parse_line("t sensor=a value=-3").value, -3.0)
        with self.assertRaises(ValueError):
            parse_line("t sensor=a value=abc")

    def test_p95(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 21)]
        self.assertEqual(summary(rs)["a"]["p95"], 19.0)
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 101)]
        self.assertEqual(summary(rs)["a"]["p95"], 95.0)
        rs = [parse_line("t sensor=a value=7")]
        self.assertEqual(summary(rs)["a"]["p95"], 7.0)
        rs = [parse_line(f"t sensor=a value={v}") for v in range(1, 11)]
        self.assertEqual(summary(rs)["a"]["p95"], 10.0)

    def test_parse_lines_skips(self):
        lines = ["t sensor=a value=1", "", "   ", "garbage", "t sensor=a value=x", "t sensor=b value=2"]
        records, skipped = parse_lines(lines)
        self.assertEqual(len(records), 2)
        self.assertEqual(skipped, 2)


class TestCli(unittest.TestCase):
    def test_cli_output(self):
        import io
        import contextlib
        import tempfile
        import os
        import telemetry.cli

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("t sensor=a value=1\n")
            f.write("t sensor=a value=2\n")
            f.write("\n")
            f.write("bad line here\n")
            path = f.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                telemetry.cli.main(path)
            out = buf.getvalue().splitlines()
            self.assertEqual(out[-1], "skipped 1")
            self.assertTrue(any(line.startswith("a: n=") for line in out))
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()