import unittest
from telemetry.parse import parse_line
from telemetry.stats import summary


class TestTelemetry(unittest.TestCase):
    def test_parse(self):
        r = parse_line("2026-12-05T10:00:00Z sensor=temp1 value=21.5")
        self.assertEqual((r.sensor, r.value), ("temp1", 21.5))

    def test_summary_basic(self):
        rs = [parse_line(f"t sensor=a value={v}") for v in (1, 2, 3)]
        s = summary(rs)["a"]
        self.assertEqual((s["n"], s["min"], s["max"]), (3, 1.0, 3.0))


if __name__ == "__main__":
    unittest.main()
