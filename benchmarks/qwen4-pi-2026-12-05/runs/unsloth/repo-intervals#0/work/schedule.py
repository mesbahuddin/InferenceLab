"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Returns a sorted list of (start, end). Empty intervals (start >= end)
    are dropped. Input may be in any order.
    """
    intervals = sorted(iv for iv in intervals if iv[0] < iv[1])
    out = []
    for s, e in intervals:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Free [start, end) gaps not covered by busy intervals.

    busy may be unsorted, overlapping, and may extend outside the window.
    Returns a sorted list of (s, e) tuples for gaps of length >= min_len.
    """
    if start >= end:
        return []
    merged = merge(busy)
    out = []
    cur = start
    for s, e in merged:
        s = max(s, start)
        e = min(e, end)
        if s >= e:
            continue
        if s > cur:
            if s - cur >= min_len:
                out.append((cur, s))
        cur = max(cur, e)
    if cur < end and end - cur >= min_len:
        out.append((cur, end))
    return out