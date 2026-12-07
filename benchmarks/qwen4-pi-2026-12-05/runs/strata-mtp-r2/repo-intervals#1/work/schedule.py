"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Empty intervals
    (start >= end) are dropped. Input may be in any order.
    """
    out = []
    for s, e in sorted(intervals):
        if s >= e:
            continue
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Free [start, end) gaps not covered by busy intervals.

    busy may be in any order, may overlap, and may extend outside the
    window [start, end). Returns a sorted list of (start, end) tuples
    for gaps at least min_len long.
    """
    out = []
    cursor = start
    for s, e in merge(busy):
        if e <= start:
            continue
        if s >= end:
            break
        s = max(s, start)
        e = min(e, end)
        if s > cursor:
            out.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        out.append((cursor, end))
    return [(s, e) for s, e in out if e - s >= min_len]