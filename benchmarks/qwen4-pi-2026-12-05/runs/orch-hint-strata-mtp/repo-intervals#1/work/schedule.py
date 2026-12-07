"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Drops empty intervals (start >= end), does not mutate the input,
    and returns a sorted list of (start, end) tuples.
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
    """Return free [start, end) gaps inside the window [start, end).

    busy may be unsorted, overlapping, touching, contain empty intervals,
    and may extend outside the window. Only gaps with length >= min_len
    are kept; no zero-length gaps are returned. Returns [] if start >= end.
    """
    if start >= end:
        return []
    clipped = merge(
        (max(s, start), min(e, end)) for s, e in busy if max(s, start) < min(e, end)
    )
    gaps = []
    cursor = start
    for s, e in clipped:
        if s > cursor:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        gaps.append((cursor, end))
    return [g for g in gaps if g[1] - g[0] >= min_len]
