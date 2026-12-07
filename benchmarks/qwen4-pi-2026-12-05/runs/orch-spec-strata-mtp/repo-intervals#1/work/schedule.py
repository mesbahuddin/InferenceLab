"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping AND touching [start, end) intervals.

    Input may be in any order and may contain empty intervals (start >= end),
    which are dropped. Returns a sorted list of (start, end) tuples without
    mutating the input.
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
    """Return free [start, end) gaps in the window [start, end).

    busy intervals may be in any order, may overlap/touch, may be empty,
    and may extend outside the window. Only gaps with length >= min_len are
    kept; zero-length gaps are never returned. Returns [] if start >= end.
    """
    if start >= end:
        return []
    clipped = [
        (max(s, start), min(e, end))
        for s, e in busy
        if s < end and e > start and s < e
    ]
    free = []
    cursor = start
    for s, e in sorted(clipped):
        if s > cursor:
            free.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        free.append((cursor, end))
    return [(s, e) for s, e in free if e - s >= min_len and e > s]