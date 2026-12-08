"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Empty intervals (start >= end) are dropped. The input may be in any
    order. Returns a sorted list of (start, end).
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
    """Free [start, end) gaps inside the window [start, end).

    `busy` is in any order, may overlap, and may extend outside the window.
    Returns a sorted list of (start, end) gaps at least `min_len` long.
    """
    window = merge([(start, end)])
    if not window:
        return []
    w_start, w_end = window[0]

    clipped = []
    for s, e in merge(busy):
        if e <= w_start or s >= w_end:
            continue
        clipped.append((max(s, w_start), min(e, w_end)))
    clipped.sort()

    gaps = []
    cursor = w_start
    for s, e in clipped:
        if s > cursor and s - cursor >= min_len:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if w_end > cursor and w_end - cursor >= min_len:
        gaps.append((cursor, w_end))
    return gaps