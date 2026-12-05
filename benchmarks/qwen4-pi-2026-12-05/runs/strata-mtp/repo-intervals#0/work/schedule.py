"""Booking helpers. Times are integers (minutes)."""


def _normalized(intervals):
    """Sort intervals by start and drop empty ones (start >= end)."""
    return sorted((s, e) for s, e in intervals if s < e)


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end). Intervals may be in any order;
    empty intervals (start >= end) are dropped.
    """
    out = []
    for s, e in _normalized(intervals):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Free [start, end) gaps inside the window [start, end).

    `busy` may be in any order, may overlap, and may extend outside the
    window. Returns a sorted list of (start, end) gaps, keeping only gaps
    at least `min_len` long.
    """
    gaps = []
    cursor = start
    for bs, be in merge(busy):
        # Clip the busy interval to the window.
        bs, be = max(bs, start), min(be, end)
        if bs >= be:
            continue  # outside the window
        if bs > cursor:
            gaps.append((cursor, bs))
        cursor = max(cursor, be)
    if cursor < end:
        gaps.append((cursor, end))
    return [(s, e) for s, e in gaps if e - s >= min_len]