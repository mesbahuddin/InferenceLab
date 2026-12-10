"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Empty intervals
    (start >= end) are dropped.
    """
    iv = sorted((s, e) for s, e in intervals if s < e)
    out = []
    for s, e in iv:
        if out and s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return the free [start, end) gaps inside the window, sorted.

    Only gaps of length >= min_len are kept. busy may be in any order,
    may overlap, and may extend outside the window.
    """
    if start >= end:
        return []
    gaps = []
    cur = start
    for s, e in merge(busy):
        s = max(s, start)
        e = min(e, end)
        if s >= e:
            continue
        if s > cur:
            if s - cur >= min_len:
                gaps.append((cur, s))
        if e > cur:
            cur = e
        if cur >= end:
            break
    if cur < end and end - cur >= min_len:
        gaps.append((cur, end))
    return gaps
