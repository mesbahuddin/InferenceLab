"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Empty intervals
    (start >= end) are dropped. Touching intervals (one ends exactly
    where the next starts) are merged.
    """
    ivs = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in ivs:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return the free [start, end) gaps inside the window [start, end).

    busy is in any order, may overlap, and may extend outside the window.
    Returns a sorted list of (start, end) tuples, keeping only gaps at
    least min_len long. Empty gaps are never returned.
    """
    merged = merge(iv for iv in busy if iv[0] < end and iv[1] > start)
    gaps = []
    cursor = start
    for s, e in merged:
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        cursor = max(cursor, e)
    if end > cursor and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps