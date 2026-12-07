"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Drops empty intervals (start >= end), sorts by start, and returns a
    sorted list of (start, end) tuples. The input is not mutated.
    """
    valid = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in valid:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free [start, end) gaps not covered by busy intervals.

    busy may be unsorted, overlapping, contain empty intervals, and extend
    outside the window (clipped to the window; fully-outside intervals are
    ignored). Only gaps with length >= min_len are kept. Zero-length gaps
    are never returned. Returns a sorted list of (start, end) tuples.
    """
    if start >= end:
        return []
    clipped = []
    for s, e in busy:
        if e <= start or s >= end or s >= e:
            continue
        clipped.append((max(s, start), min(e, end)))
    gaps = []
    cursor = start
    for s, e in merge(clipped):
        if s > cursor:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        gaps.append((cursor, end))
    return [(s, e) for s, e in gaps if e - s >= min_len]
