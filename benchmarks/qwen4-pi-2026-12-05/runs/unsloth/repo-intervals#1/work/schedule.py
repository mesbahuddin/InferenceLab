"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples; intervals with
    start >= end are dropped. The input may be in any order.
    """
    items = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in items:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return the free [start, end) gaps inside the window [start, end).

    `busy` may be unsorted, may overlap, and may extend outside the
    window. Returns a sorted list of (start, end) tuples, keeping only
    gaps at least `min_len` long. Empty windows yield an empty list.
    """
    if start >= end:
        return []
    merged = merge([(max(s, start), min(e, end)) for s, e in busy
                    if s < end and e > start])
    gaps = []
    cursor = start
    for s, e in merged:
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps