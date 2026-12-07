import math
import re
from dataclasses import dataclass

LINE = re.compile(r"^(\S+) sensor=(\w+) value=([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)$")


@dataclass
class Record:
    time: str
    sensor: str
    value: float


def parse_line(line):
    m = LINE.match(line.strip())
    if not m:
        raise ValueError(f"bad line: {line!r}")
    value = float(m.group(3))
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"bad line: {line!r}")
    return Record(m.group(1), m.group(2), value)


def parse_lines(lines):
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