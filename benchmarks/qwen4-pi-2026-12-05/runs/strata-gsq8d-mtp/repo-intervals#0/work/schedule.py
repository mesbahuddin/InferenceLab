"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end). Empty intervals (start >= end)
    are dropped. The input may be in any order and may overlap.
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
    """Return the free [start, end) gaps inside the window [start, end).

    busy is in any order, may overlap, and may extend outside the window.
    Returns a sorted list of (start, end) tuples for gaps at least min_len
    long.
    """
    merged = merge(busy)
    gaps = []
    cursor = start
    for s, e in merged:
        # Only consider busy intervals that overlap the window.
        s = max(s, start)
        e = min(e, end)
        if e <= s:
            continue
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        cursor = max(cursor, e)
        if cursor >= end:
            break
    if cursor < end and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps