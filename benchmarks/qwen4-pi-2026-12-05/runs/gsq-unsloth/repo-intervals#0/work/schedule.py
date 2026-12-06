"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Accepts intervals in any order, drops empty intervals (start >= end),
    and returns a sorted list of (start, end) tuples.
    """
    clean = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in clean:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free [start, end) gaps inside the window [start, end).

    busy is in any order, may overlap, and may extend outside the window.
    Only gaps of length >= min_len are kept; the result is sorted.
    """
    if end <= start:
        return []
    merged = merge((max(s, start), min(e, end)) for s, e in busy if s < e)
    out = []
    cursor = start
    for s, e in merged:
        if s > cursor and s - cursor >= min_len:
            out.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end and end - cursor >= min_len:
        out.append((cursor, end))
    return out
