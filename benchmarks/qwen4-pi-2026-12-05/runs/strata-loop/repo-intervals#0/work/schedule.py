"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Accepts intervals in any order. Empty intervals (start >= end) are
    dropped. Returns a sorted list of (start, end) tuples.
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
    """Free [start, end) gaps inside the window, at least min_len long.

    busy intervals may be in any order, may overlap, and may extend
    outside the window. Empty intervals are dropped. Returns a sorted
    list of (start, end) tuples.
    """
    slots = []
    cursor = start
    for s, e in merge(busy):
        # Clip the busy interval to the window.
        s = max(s, start)
        e = min(e, end)
        if s >= e:
            continue
        if s > cursor:
            slots.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        slots.append((cursor, end))
    return [(s, e) for s, e in slots if e - s >= min_len]