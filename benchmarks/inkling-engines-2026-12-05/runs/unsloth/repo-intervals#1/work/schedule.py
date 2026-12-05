"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Intervals with
    start >= end are dropped.
    """
    ivs = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in ivs:
        if out and s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return the free [start, end) gaps inside the window, sorted.

    busy is in any order, may overlap, and may extend outside the window.
    Only gaps at least min_len long are kept.
    """
    if start >= end:
        return []
    gaps = []
    cur = start
    for s, e in merge(busy):
        if e <= cur:
            continue
        if s >= end:
            break
        s = max(s, cur)
        e = min(e, end)
        if s > cur:
            gaps.append((cur, s))
        cur = max(cur, e)
    if cur < end:
        gaps.append((cur, end))
    return [(s, e) for s, e in gaps if e - s >= min_len]
