import re
from dataclasses import dataclass

LINE = re.compile(r"^(\S+) sensor=(\w+) value=(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|-?\.\d+(?:[eE][+-]?\d+)?)$")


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
    """Parse lines, skipping bad ones. Returns (records, skipped) where
    skipped counts non-blank lines that failed to parse."""
    records = []
    skipped = 0
    for l in lines:
        if not l.strip():
            continue  # blank lines are skipped but not counted
        try:
            records.append(parse_line(l))
        except ValueError:
            skipped += 1
    return tuple(records), skipped
