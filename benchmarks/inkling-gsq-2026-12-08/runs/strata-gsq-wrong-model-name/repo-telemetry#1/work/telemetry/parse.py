import re
from dataclasses import dataclass

LINE = re.compile(r"^(\S+) sensor=(\w+) value=([0-9.]+)$")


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
