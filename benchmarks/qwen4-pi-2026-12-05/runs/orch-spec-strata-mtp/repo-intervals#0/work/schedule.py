"""Booking helpers. Times are integers (minutes). Intervals are half-open [start, end)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Accepts intervals in any order (tuples or lists). Empty intervals
    (start >= end) are dropped. The input is not mutated. Returns a sorted
    list of (start, end) tuples.
    """
    valid = sorted((int(s), int(e)) for s, e in intervals if s < e)
    out = []
    for s, e in valid:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free [start, end) gaps within the window [start, end).

    busy may be in any order, may overlap or touch, may contain empty
    intervals, and may extend outside the window. Only gaps with length
    >= min_len are kept; zero-length gaps are never returned. Returns []
    for an empty window (start >= end).
    """
    if start >= end:
        return []
    clipped = merge([(max(s, start), min(e, end)) for s, e in busy if s < end and e > start])
    gaps = []
    cursor = start
    for s, e in clipped:
        if s > cursor:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        gaps.append((cursor, end))
    return [g for g in gaps if g[1] - g[0] >= min_len]