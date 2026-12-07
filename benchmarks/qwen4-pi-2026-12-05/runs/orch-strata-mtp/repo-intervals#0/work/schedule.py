"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Empty intervals (start >= end) are dropped. Input may be in any order
    and items may be lists or tuples; the input is not mutated.
    Returns a sorted list of (start, end) tuples.
    """
    cleaned = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in cleaned:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free gaps within the window [start, end).

    ``busy`` is a collection of [start, end) intervals in any order; they may
    overlap and may extend partly or fully outside the window. They are merged
    and clipped to the window, then the gaps between them are returned as a
    sorted list of (s, e) tuples. Only non-empty gaps with length
    (e - s) >= min_len are included. Returns [] if start >= end.
    """
    if start >= end:
        return []
    clipped = []
    for s, e in merge(busy):
        cs, ce = max(s, start), min(e, end)
        if cs < ce:
            clipped.append((cs, ce))
    gaps = []
    cursor = start
    for s, e in clipped:
        if s > cursor and s - cursor >= min_len:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps