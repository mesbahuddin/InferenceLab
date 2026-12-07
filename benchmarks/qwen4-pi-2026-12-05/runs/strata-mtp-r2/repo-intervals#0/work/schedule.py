"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping or touching [start, end) intervals.

    Accepts intervals in any order. Empty intervals (start >= end) are dropped.
    Returns a sorted list of (start, end) tuples.
    """
    out = []
    for s, e in sorted(intervals):
        if e <= s:
            continue
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free [start, end) gaps, clipped to the window.

    busy is in any order, may overlap, and may extend outside the window.
    Only gaps at least min_len long are kept.
    Returns a sorted list of (start, end) tuples.
    """
    out = []
    cursor = start
    for s, e in merge(busy):
        # clip to window
        s = max(s, start)
        e = min(e, end)
        if e <= s:
            continue
        if s > cursor:
            if s - cursor >= min_len:
                out.append((cursor, s))
        cursor = max(cursor, e)
        if cursor >= end:
            break
    if cursor < end and end - cursor >= min_len:
        out.append((cursor, end))
    return out