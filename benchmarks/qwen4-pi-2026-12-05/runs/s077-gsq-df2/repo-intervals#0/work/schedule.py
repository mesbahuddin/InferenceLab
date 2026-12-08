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
    """Free [start, end) gaps inside the window [start, end).

    busy may be in any order, may overlap, and may extend outside the
    window. Returns a sorted list of (start, end) gap tuples, keeping
    only gaps at least min_len long.
    """
    ws, we = max(start, 0), end
    if ws >= we:
        return []
    merged = [(max(s, ws), min(e, we)) for s, e in merge(busy)]
    merged = [(s, e) for s, e in merged if s < e]
    gaps = []
    cursor = ws
    for s, e in merged:
        if s > cursor and s - cursor >= min_len:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < we and we - cursor >= min_len:
        gaps.append((cursor, we))
    return gaps