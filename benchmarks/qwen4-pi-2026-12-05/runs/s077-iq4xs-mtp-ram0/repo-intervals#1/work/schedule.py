"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end). Empty intervals (start >= end) are
    dropped. The input may be in any order and may overlap.
    """
    out = []
    for s, e in sorted(intervals):
        if s >= e:  # empty interval
            continue
        if out and s <= out[-1][1]:  # overlap or touch
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Free [start, end) gaps within the window [start, end).

    busy may be unsorted, overlapping, and may extend outside the window.
    Returns a sorted list of (start, end) tuples, keeping only gaps of
    length >= min_len.
    """
    if end <= start:
        return []
    out = []
    cur = start
    for s, e in merge(busy):
        s = max(s, start)
        e = min(e, end)
        if s >= e:
            continue
        if s > cur:
            if s - cur >= min_len:
                out.append((cur, s))
        cur = max(cur, e)
        if cur >= end:
            break
    if end - cur >= min_len and end > cur:
        out.append((cur, end))
    return out