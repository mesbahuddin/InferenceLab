"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Empty intervals
    (start >= end) are dropped.
    """
    valid = [(s, e) for s, e in intervals if s < e]
    valid.sort()
    out = []
    for s, e in valid:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return the free gaps inside the window [start, end).

    ``busy`` is a list of [start, end) intervals in any order; they may
    overlap and may extend outside the window. Gaps are returned as a
    sorted list of (start, end) tuples, keeping only gaps at least
    ``min_len`` long.
    """
    if start >= end:
        return []
    clipped = merge(
        (max(s, start), min(e, end))
        for s, e in busy
        if s < e and s < end and e > start
    )
    gaps = []
    cursor = start
    for s, e in clipped:
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        cursor = max(cursor, e)
    if end > cursor and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps