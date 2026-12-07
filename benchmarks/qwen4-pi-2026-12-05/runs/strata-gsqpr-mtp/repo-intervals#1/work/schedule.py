"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples; intervals with
    start >= end are dropped. Input order doesn't matter.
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
    """Free [start, end) gaps inside the window [start, end).

    ``busy`` is a collection of intervals in any order; they may overlap
    and may extend outside the window. Returns a sorted list of
    (start, end) tuples for gaps at least ``min_len`` long.
    """
    busy = merge(b for b in busy if b[0] < end and start < b[1])
    free = []
    cursor = start
    for s, e in busy:
        s, e = max(s, start), min(e, end)
        if s > cursor:
            free.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        free.append((cursor, end))
    return [(s, e) for s, e in free if e - s >= min_len]