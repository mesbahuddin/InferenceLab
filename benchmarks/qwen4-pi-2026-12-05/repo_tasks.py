"""Small Python repositories for the Pi test: each has a bug to fix and a feature to add, visible tests the agent can
run, and hidden tests the grader runs afterwards. REFERENCE holds a correct version of each changed file; check_tasks()
proves the hidden tests fail on the given code and pass on the reference, so a task is neither broken nor already solved.

Usage: python -I repo_tasks.py        (runs check_tasks)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

TASKS = []


def task(id, prompt, files, hidden, reference):
    TASKS.append({"id": id, "prompt": prompt, "files": files, "hidden": hidden, "reference": reference})


# ---------------------------------------------------------------- COBS framing

task("repo-cobs",
     "cobs.py implements Consistent Overhead Byte Stuffing for our UART framing. Two problems:\n"
     "1. encode() crashes on frames with long runs of non-zero bytes (we send 300-byte sensor dumps with no zeros).\n"
     "2. decode() is not written yet.\n"
     "Fix encode() and implement decode() so they follow standard COBS exactly (the trailing 0x00 frame delimiter is "
     "NOT part of encode()'s output or decode()'s input). decode() must raise ValueError for malformed input: a zero "
     "byte inside the data, or a code byte that points past the end. decode(encode(x)) == x for every bytes x.",
     {"cobs.py": '''"""Consistent Overhead Byte Stuffing (COBS)."""


def encode(data: bytes) -> bytes:
    """COBS-encode data. The 0x00 frame delimiter is not appended."""
    out = bytearray()
    block = bytearray()
    for b in data:
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    """Decode one COBS frame (without its 0x00 delimiter)."""
    raise NotImplementedError
''',
      "tests/test_cobs.py": '''import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\\x11\\x22\\x00\\x33"), b"\\x03\\x11\\x22\\x02\\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\\x00", b"abc", b"a\\x00b\\x00"):
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
'''},
     '''import os, random, unittest
from cobs import encode, decode

V = [  # Wikipedia's examples, without the trailing delimiter
    (b"\\x00", b"\\x01\\x01"),
    (b"\\x00\\x00", b"\\x01\\x01\\x01"),
    (b"\\x00\\x11\\x00", b"\\x01\\x02\\x11\\x01"),
    (b"\\x11\\x22\\x00\\x33", b"\\x03\\x11\\x22\\x02\\x33"),
    (b"\\x11\\x22\\x33\\x44", b"\\x05\\x11\\x22\\x33\\x44"),
    (b"\\x11\\x00\\x00\\x00", b"\\x02\\x11\\x01\\x01\\x01"),
    (bytes(range(1, 255)), b"\\xff" + bytes(range(1, 255))),
    (bytes(range(0, 255)), b"\\x01\\xff" + bytes(range(1, 255))),
    (bytes(range(1, 256)), b"\\xff" + bytes(range(1, 255)) + b"\\x02\\xff"),
    (bytes(range(2, 256)) + b"\\x00", b"\\xff" + bytes(range(2, 256)) + b"\\x01\\x01"),
    (bytes(range(3, 256)) + b"\\x00\\x01", b"\\xfe" + bytes(range(3, 256)) + b"\\x02\\x01"),
]


class Hidden(unittest.TestCase):
    def test_vectors(self):
        for raw, enc in V:
            self.assertEqual(encode(raw), enc, raw[:8])
            self.assertEqual(decode(enc), raw, raw[:8])

    def test_long_runs(self):
        for n in (253, 254, 255, 300, 508, 509, 1000):
            x = bytes((i % 255) + 1 for i in range(n))
            e = encode(x)
            self.assertNotIn(0, e)
            self.assertEqual(decode(e), x)

    def test_random(self):
        rng = random.Random(5)
        for _ in range(400):
            n = rng.choice([0, 1, 2, 10, 253, 254, 255, 256, 600])
            x = bytes(rng.choice([0, rng.randrange(1, 256)]) if rng.random() < 0.2 else rng.randrange(1, 256) for _ in range(n))
            e = encode(x)
            self.assertNotIn(0, e)
            self.assertEqual(decode(e), x)

    def test_malformed(self):
        for bad in (b"\\x03\\x11\\x00\\x33", b"\\x05\\x11\\x22", b"\\x00"):
            with self.assertRaises(ValueError):
                decode(bad)


if __name__ == "__main__":
    unittest.main()
''',
     {"cobs.py": '''def encode(data: bytes) -> bytes:
    out = bytearray()
    block = bytearray()
    for i, b in enumerate(data):
        if b == 0:
            out.append(len(block) + 1); out += block; block.clear()
        else:
            block.append(b)
            if len(block) == 254:
                out.append(0xFF); out += block; block.clear()
                if i == len(data) - 1:
                    return bytes(out)
    out.append(len(block) + 1); out += block
    return bytes(out)


def decode(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data):
        code = data[i]
        if code == 0 or i + code > len(data):
            raise ValueError("bad code")
        block = data[i + 1:i + code]
        if 0 in block:
            raise ValueError("zero in data")
        out += block
        i += code
        if code != 0xFF and i < len(data):
            out.append(0)
    return bytes(out)
'''})

# ---------------------------------------------------------------- CRC-16 variants

task("repo-crc",
     "crc.py should compute CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection, xorout 0), but its result "
     "does not match our device: the standard check value for b'123456789' is 0x29B1. Fix it. It must stay "
     "chainable: crc16_ccitt_false(b, crc16_ccitt_false(a)) == crc16_ccitt_false(a + b).\n"
     "Then add two more functions with the same chainable signature (data, crc=<init>) -> int:\n"
     "- crc16_xmodem(data, crc=0): CRC-16/XMODEM, check value 0x31C3\n"
     "- crc16_kermit(data, crc=0): CRC-16/KERMIT (reflected, poly 0x1021 reflected = 0x8408, init 0), check value 0x2189\n"
     "Results are always 16-bit unsigned ints.",
     {"crc.py": '''"""CRC-16 routines used by the bootloader protocol."""


def crc16_ccitt_false(data: bytes, crc: int = 0xFFFF) -> int:
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x1021
            else:
                crc >>= 1
    return crc
''',
      "tests/test_crc.py": '''import unittest
from crc import crc16_ccitt_false


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)


if __name__ == "__main__":
    unittest.main()
'''},
     '''import random, unittest
import crc


def ref(data, poly, init, refin):
    c = init
    for b in data:
        if refin:
            c ^= b
            for _ in range(8):
                c = (c >> 1) ^ (0x8408 if c & 1 else 0)
        else:
            c ^= b << 8
            for _ in range(8):
                c = ((c << 1) ^ poly) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


class Hidden(unittest.TestCase):
    def test_checks(self):
        self.assertEqual(crc.crc16_ccitt_false(b"123456789"), 0x29B1)
        self.assertEqual(crc.crc16_xmodem(b"123456789"), 0x31C3)
        self.assertEqual(crc.crc16_kermit(b"123456789"), 0x2189)

    def test_empty(self):
        self.assertEqual(crc.crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc.crc16_xmodem(b""), 0)
        self.assertEqual(crc.crc16_kermit(b""), 0)

    def test_random_and_chain(self):
        rng = random.Random(9)
        for _ in range(200):
            a = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 40)))
            b = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 40)))
            for f, args in ((crc.crc16_ccitt_false, (0x1021, 0xFFFF, False)), (crc.crc16_xmodem, (0x1021, 0, False)),
                            (crc.crc16_kermit, (0x1021, 0, True))):
                self.assertEqual(f(a + b), ref(a + b, *args))
                self.assertEqual(f(b, f(a)), f(a + b))
                self.assertTrue(0 <= f(a) <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()
''',
     {"crc.py": '''def _msb(data, crc):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def crc16_ccitt_false(data, crc=0xFFFF):
    return _msb(data, crc)


def crc16_xmodem(data, crc=0):
    return _msb(data, crc)


def crc16_kermit(data, crc=0):
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return crc
'''})

# ---------------------------------------------------------------- ring buffer

task("repo-ringbuf",
     "ring.py has the byte ring buffer our host-side UART simulator uses. It loses data: when it is completely full it "
     "reports itself as empty, and reads that wrap past the end of the storage come back short. Fix it so a "
     "RingBuffer(capacity) holds exactly `capacity` bytes (put() writes as many bytes as fit and returns how many; it "
     "never overwrites unread data; get(n) returns up to n bytes in FIFO order). Also add peek(n), which returns the "
     "same bytes get(n) would but without consuming them. Keep the existing public API (put, get, free, len()).",
     {"ring.py": '''"""Byte ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int):
        self.buf = bytearray(capacity)
        self.capacity = capacity
        self.head = 0      # next write index
        self.tail = 0      # next read index

    def __len__(self):
        return (self.head - self.tail) % self.capacity

    def free(self):
        return self.capacity - len(self)

    def put(self, data: bytes) -> int:
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.head + i) % self.capacity] = data[i]
        self.head = (self.head + n) % self.capacity
        return n

    def get(self, n: int) -> bytes:
        n = min(n, len(self))
        end = self.tail + n
        out = bytes(self.buf[self.tail:end])
        self.tail = end % self.capacity
        return out
''',
      "tests/test_ring.py": '''import unittest
from ring import RingBuffer


class TestRing(unittest.TestCase):
    def test_basic(self):
        r = RingBuffer(8)
        self.assertEqual(r.put(b"abc"), 3)
        self.assertEqual(len(r), 3)
        self.assertEqual(r.get(2), b"ab")
        self.assertEqual(r.get(5), b"c")


if __name__ == "__main__":
    unittest.main()
'''},
     '''import collections, random, unittest
from ring import RingBuffer


class Hidden(unittest.TestCase):
    def test_full(self):
        r = RingBuffer(4)
        self.assertEqual(r.put(b"abcdef"), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual(r.free(), 0)
        self.assertEqual(r.put(b"x"), 0)
        self.assertEqual(r.get(10), b"abcd")
        self.assertEqual(len(r), 0)

    def test_wrap_and_peek(self):
        r = RingBuffer(5)
        r.put(b"abcd"); r.get(3); r.put(b"efgh")
        self.assertEqual(r.peek(5), b"defgh")
        self.assertEqual(len(r), 5)
        self.assertEqual(r.get(5), b"defgh")

    def test_model(self):
        rng = random.Random(3)
        for cap in (1, 2, 3, 7, 16):
            r, m = RingBuffer(cap), collections.deque()
            for _ in range(3000):
                op = rng.random()
                if op < 0.45:
                    d = bytes(rng.randrange(256) for _ in range(rng.randrange(0, cap + 3)))
                    n = r.put(d)
                    want = min(len(d), cap - len(m))
                    self.assertEqual(n, want)
                    m.extend(d[:n])
                elif op < 0.9:
                    k = rng.randrange(0, cap + 3)
                    want = bytes(list(m)[:k])
                    self.assertEqual(r.get(k), want)
                    for _ in range(len(want)):
                        m.popleft()
                else:
                    k = rng.randrange(0, cap + 3)
                    self.assertEqual(r.peek(k), bytes(list(m)[:k]))
                self.assertEqual(len(r), len(m))
                self.assertEqual(r.free(), cap - len(m))


if __name__ == "__main__":
    unittest.main()
''',
     {"ring.py": '''class RingBuffer:
    def __init__(self, capacity):
        self.buf = bytearray(capacity); self.capacity = capacity; self.tail = 0; self.count = 0

    def __len__(self):
        return self.count

    def free(self):
        return self.capacity - self.count

    def put(self, data):
        n = min(len(data), self.free())
        for i in range(n):
            self.buf[(self.tail + self.count + i) % self.capacity] = data[i]
        self.count += n
        return n

    def peek(self, n):
        n = min(n, self.count)
        return bytes(self.buf[(self.tail + i) % self.capacity] for i in range(n))

    def get(self, n):
        out = self.peek(n)
        self.tail = (self.tail + len(out)) % self.capacity if self.capacity else 0
        self.count -= len(out)
        return out
'''})

# ---------------------------------------------------------------- intervals

task("repo-intervals",
     "schedule.py merges busy [start, end) time intervals for our test-bench booking tool. merge() gives wrong results "
     "when the input is not sorted, and it keeps intervals that touch (one ends exactly where the next starts) apart; "
     "they must be merged. Fix merge() (it returns a sorted list of (start, end) tuples; empty intervals with start >= "
     "end are dropped).\n"
     "Then add free_slots(busy, start, end, min_len=0): the free [start, end) gaps inside the window [start, end), "
     "as a sorted list of (start, end) tuples, keeping only gaps at least min_len long. busy is in any order, may "
     "overlap, and may extend outside the window.",
     {"schedule.py": '''"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals. Returns a sorted list of (start, end)."""
    out = []
    for s, e in intervals:
        if out and s < out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out
''',
      "tests/test_schedule.py": '''import unittest
from schedule import merge


class TestMerge(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])


if __name__ == "__main__":
    unittest.main()
'''},
     '''import random, unittest
from schedule import merge, free_slots


def ref_free(busy, start, end, min_len=0):
    t = [False] * (end - start)
    for s, e in busy:
        for x in range(max(s, start), min(e, end)):
            t[x - start] = True
    out, i = [], 0
    while i < len(t):
        if not t[i]:
            j = i
            while j < len(t) and not t[j]:
                j += 1
            if j - i >= min_len and j > i:
                out.append((start + i, start + j))
            i = j
        else:
            i += 1
    return out


class Hidden(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(merge([(5, 7), (1, 3), (3, 4)]), [(1, 4), (5, 7)])
        self.assertEqual(merge([(4, 4), (1, 2)]), [(1, 2)])
        self.assertEqual(merge([]), [])
        self.assertEqual(merge([(0, 10), (2, 3), (9, 12)]), [(0, 12)])

    def test_free(self):
        self.assertEqual(free_slots([(10, 20)], 0, 30), [(0, 10), (20, 30)])
        self.assertEqual(free_slots([(-5, 3), (25, 40)], 0, 30, min_len=5), [(3, 25)])
        self.assertEqual(free_slots([], 0, 30, min_len=31), [])
        self.assertEqual(free_slots([(0, 30)], 0, 30), [])

    def test_random(self):
        rng = random.Random(11)
        for _ in range(300):
            busy = []
            for _ in range(rng.randrange(0, 8)):
                s = rng.randrange(-10, 60)
                busy.append((s, s + rng.randrange(-2, 15)))
            m = merge(busy)
            self.assertEqual(m, sorted(m))
            for (a, b), (c, d) in zip(m, m[1:]):
                self.assertLess(b, c)
            lo, hi, k = rng.randrange(0, 20), rng.randrange(20, 50), rng.randrange(0, 6)
            self.assertEqual(free_slots(busy, lo, hi, k), ref_free(busy, lo, hi, k))


if __name__ == "__main__":
    unittest.main()
''',
     {"schedule.py": '''def merge(intervals):
    out = []
    for s, e in sorted(i for i in intervals if i[0] < i[1]):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    out, t = [], start
    for s, e in merge(busy):
        if e <= t:
            continue
        if s >= end:
            break
        if s > t and s - t >= min_len:
            out.append((t, min(s, end)))
        t = max(t, e)
    if t < end and end - t >= min_len:
        out.append((t, end))
    return [g for g in out if g[0] < g[1] and g[1] - g[0] >= min_len]
'''})

# ---------------------------------------------------------------- INI-style config

task("repo-config",
     "cfg.py parses the INI-style config files our test fixtures use. Fix and extend parse(text), which returns "
     "{section: {key: value}} with keys before any [section] in section \"\":\n"
     "1. Bug: inline comments are kept in the value. A ';' or '#' that follows whitespace starts a comment "
     "(`baud = 115200 ; default` gives '115200'); a whole line starting with ';' or '#' is a comment.\n"
     "2. Double-quoted values: `name = \"a ; b # c\"` gives 'a ; b # c' (quotes removed, comment characters inside "
     "kept, and a comment may follow the closing quote). Inside quotes \\\" is a quote and \\\\ is a backslash.\n"
     "3. A line ending in a backslash continues on the next line: the backslash is removed and the next line is "
     "appended with its leading whitespace stripped.\n"
     "4. A line that is not blank, a comment, a [section] or key = value raises ValueError whose message contains "
     "'line N' (N counted from 1 in the original text).\n"
     "Keys and unquoted values are stripped of surrounding whitespace; a repeated key keeps the last value.",
     {"cfg.py": '''"""Tiny INI-style parser for test fixtures."""


def parse(text):
    data = {"": {}}
    section = ""
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        key, value = line.split("=", 1)
        data[section][key.strip()] = value.strip()
    return data
''',
      "tests/test_cfg.py": '''import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\\n[uart]\\nbaud = 9600\\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")


if __name__ == "__main__":
    unittest.main()
'''},
     r'''import unittest
from cfg import parse


class Hidden(unittest.TestCase):
    def test_inline_comments(self):
        d = parse("[uart]\nbaud = 115200 ; default\nparity = none # or even\nurl = http://x/#frag\n")
        self.assertEqual(d["uart"], {"baud": "115200", "parity": "none", "url": "http://x/#frag"})

    def test_quotes(self):
        d = parse('name = "a ; b # c"  ; comment\nq = "say \\"hi\\" \\\\ ok"\nempty = ""\n')
        self.assertEqual(d[""]["name"], "a ; b # c")
        self.assertEqual(d[""]["q"], 'say "hi" \\ ok')
        self.assertEqual(d[""]["empty"], "")

    def test_continuation(self):
        d = parse("[s]\nlist = one, \\\n    two, \\\n    three\nnext = 2\n")
        self.assertEqual(d["s"]["list"], "one, two, three")
        self.assertEqual(d["s"]["next"], "2")

    def test_errors(self):
        with self.assertRaisesRegex(ValueError, r"line 3\b"):
            parse("[a]\nx = 1\njunk\n")
        with self.assertRaisesRegex(ValueError, r"line 4\b"):
            parse("a = 1 \\\n  2\n# c\nbad line\n")

    def test_misc(self):
        d = parse("; top\n# top\nk=v\n[ s ]\nk = 1\nk = 2\n")
        self.assertEqual(d[""]["k"], "v")
        self.assertEqual(d["s"]["k"], "2")


if __name__ == "__main__":
    unittest.main()
''',
     {"cfg.py": r'''def _value(v, n):
    v = v.strip()
    if v.startswith('"'):
        out, i = [], 1
        while i < len(v):
            c = v[i]
            if c == "\\" and i + 1 < len(v) and v[i + 1] in '"\\':
                out.append(v[i + 1]); i += 2; continue
            if c == '"':
                rest = v[i + 1:].strip()
                if rest and rest[0] not in ";#":
                    raise ValueError(f"line {n}: text after quote")
                return "".join(out)
            out.append(c); i += 1
        raise ValueError(f"line {n}: unclosed quote")
    for i, c in enumerate(v):
        if c in ";#" and i > 0 and v[i - 1].isspace():
            return v[:i].strip()
    return v


def parse(text):
    data, section = {"": {}}, ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        n, line = i + 1, lines[i]
        while line.endswith("\\") and i + 1 < len(lines):
            i += 1
            line = line[:-1] + lines[i].lstrip()
        i += 1
        s = line.strip()
        if not s or s[0] in ";#":
            continue
        if s.startswith("[") and s.endswith("]"):
            section = s[1:-1].strip(); data.setdefault(section, {}); continue
        if "=" not in s:
            raise ValueError(f"line {n}: cannot parse")
        k, v = s.split("=", 1)
        data[section][k.strip()] = _value(v, n)
    return data
'''})

# ---------------------------------------------------------------- telemetry package (several files)

task("repo-telemetry",
     "The telemetry package summarises sensor log lines like `2026-12-05T10:00:00Z sensor=temp1 value=21.5`.\n"
     "1. parse_line() rejects valid values: negatives and exponents such as -1.5e-3 or 2E+4 must parse.\n"
     "2. summary() reports the wrong p95. It must be the nearest-rank 95th percentile: the ceil(0.95 * n)-th "
     "smallest value (1-based).\n"
     "3. parse_lines(lines) currently raises on the first bad line. Change it to skip lines that do not parse "
     "(blank lines included) and return a tuple (records, skipped) where skipped is the number of non-blank lines "
     "it skipped. Update cli.py, which calls it, to keep working and to print `skipped N` as its last line.\n"
     "Run the existing tests and keep them passing.",
     {"telemetry/__init__.py": "",
      "telemetry/parse.py": '''import re
from dataclasses import dataclass

LINE = re.compile(r"^(\\S+) sensor=(\\w+) value=([0-9.]+)$")


@dataclass
class Record:
    time: str
    sensor: str
    value: float


def parse_line(line):
    m = LINE.match(line.strip())
    if not m:
        raise ValueError(f"bad line: {line!r}")
    return Record(m.group(1), m.group(2), float(m.group(3)))


def parse_lines(lines):
    return [parse_line(l) for l in lines if l.strip()]
''',
      "telemetry/stats.py": '''from collections import defaultdict


def summary(records):
    """{sensor: {"n", "min", "max", "mean", "p95"}}"""
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        out[s] = {"n": len(v), "min": v[0], "max": v[-1], "mean": sum(v) / len(v), "p95": v[int(0.95 * len(v))]}
    return out
''',
      "telemetry/cli.py": '''import sys
from .parse import parse_lines
from .stats import summary


def main(path):
    with open(path, encoding="utf-8") as f:
        records = parse_lines(f)
    for sensor, s in sorted(summary(records).items()):
        print(f"{sensor}: n={s['n']} min={s['min']:g} max={s['max']:g} mean={s['mean']:.3f} p95={s['p95']:g}")


if __name__ == "__main__":
    main(sys.argv[1])
''',
      "tests/test_telemetry.py": '''import unittest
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
'''},
     '''import io, math, os, random, tempfile, unittest, contextlib
from telemetry.parse import parse_line, parse_lines
from telemetry.stats import summary
from telemetry import cli


class Hidden(unittest.TestCase):
    def test_values(self):
        for text, want in (("-1.5e-3", -0.0015), ("2E+4", 20000.0), ("-7", -7.0), ("0.5", 0.5)):
            self.assertAlmostEqual(parse_line(f"t sensor=x value={text}").value, want)

    def test_p95(self):
        for n in (1, 2, 19, 20, 21, 100, 101):
            vals = list(range(1, n + 1))
            random.Random(n).shuffle(vals)
            rs = [parse_line(f"t sensor=a value={v}") for v in vals]
            self.assertEqual(summary(rs)["a"]["p95"], math.ceil(0.95 * n))

    def test_skip(self):
        lines = ["t sensor=a value=1", "", "garbage", "t sensor=a value=x", "t sensor=b value=-2", "   "]
        records, skipped = parse_lines(lines)
        self.assertEqual([r.sensor for r in records], ["a", "b"])
        self.assertEqual(skipped, 2)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "log.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write("t sensor=a value=1\\nbad\\nt sensor=a value=3\\n")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(p)
            out = buf.getvalue().strip().splitlines()
            self.assertTrue(out[0].startswith("a: n=2"))
            self.assertEqual(out[-1].strip(), "skipped 1")


if __name__ == "__main__":
    unittest.main()
''',
     {"telemetry/parse.py": '''import re
from dataclasses import dataclass

LINE = re.compile(r"^(\\S+) sensor=(\\w+) value=([-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?)$")


@dataclass
class Record:
    time: str
    sensor: str
    value: float


def parse_line(line):
    m = LINE.match(line.strip())
    if not m:
        raise ValueError(f"bad line: {line!r}")
    return Record(m.group(1), m.group(2), float(m.group(3)))


def parse_lines(lines):
    out, skipped = [], 0
    for l in lines:
        if not l.strip():
            continue
        try:
            out.append(parse_line(l))
        except ValueError:
            skipped += 1
    return out, skipped
''',
      "telemetry/stats.py": '''import math
from collections import defaultdict


def summary(records):
    by = defaultdict(list)
    for r in records:
        by[r.sensor].append(r.value)
    out = {}
    for s, v in by.items():
        v = sorted(v)
        out[s] = {"n": len(v), "min": v[0], "max": v[-1], "mean": sum(v) / len(v), "p95": v[math.ceil(0.95 * len(v)) - 1]}
    return out
''',
      "telemetry/cli.py": '''import sys
from .parse import parse_lines
from .stats import summary


def main(path):
    with open(path, encoding="utf-8") as f:
        records, skipped = parse_lines(f)
    for sensor, s in sorted(summary(records).items()):
        print(f"{sensor}: n={s['n']} min={s['min']:g} max={s['max']:g} mean={s['mean']:.3f} p95={s['p95']:g}")
    print(f"skipped {skipped}")


if __name__ == "__main__":
    main(sys.argv[1])
'''})


# ---------------------------------------------------------------- grading

def write_repo(task, root, files=None):
    for rel, text in (files or task["files"]).items():
        p = Path(root) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")


def grade_repo(task, root):
    """Runs the hidden tests (and the visible ones, restored to their original text) in a copy of the work dir."""
    import shutil
    with tempfile.TemporaryDirectory(prefix="repo-grade-") as tmp:
        shutil.copytree(root, tmp, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        for rel, text in task["files"].items():
            if rel.startswith("tests/"):
                (Path(tmp) / rel).write_text(text, encoding="utf-8", newline="\n")
        (Path(tmp) / "tests" / "test_hidden.py").write_text(task["hidden"], encoding="utf-8", newline="\n")
        (Path(tmp) / "tests" / "__init__.py").touch()
        try:
            run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], cwd=tmp,
                                 capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return {"pass": False, "error": "timeout"}
        tail = run.stderr.strip().splitlines()
        failed = [l for l in tail if l.endswith(("... FAIL", "... ERROR"))]
        return {"pass": run.returncode == 0, "failed": failed[:8], "summary": (tail or [""])[-1][:200]}


def check_tasks():
    ok = True
    for t in TASKS:
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            write_repo(t, a)
            write_repo(t, b)
            write_repo(t, b, t["reference"])
            bad, good = grade_repo(t, a), grade_repo(t, b)
            line = f"{t['id']:16} given: {'PASS' if bad['pass'] else 'fail'}  reference: {'PASS' if good['pass'] else 'FAIL'}"
            print(line, "" if good["pass"] else good)
            ok &= (not bad["pass"]) and good["pass"]
    print("all good" if ok else "PROBLEM")
    return ok


if __name__ == "__main__":
    sys.exit(0 if check_tasks() else 1)
