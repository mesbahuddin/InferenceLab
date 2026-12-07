import re
from dataclasses import dataclass

# A float literal: optional sign, digits with optional decimal point, optional exponent.
_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
LINE = re.compile(rf"^(\S+) sensor=(\w+) value=({_NUM})$")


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
    """Parse lines, skipping blank and unparseable lines.

    Returns (records, skipped) where skipped counts the non-blank lines that
    failed to parse.
    """
    records = []
    skipped = 0
    for line in lines:
        if not line.strip():
            continue
        try:
            records.append(parse_line(line))
        except ValueError:
            skipped += 1
    return records, skipped