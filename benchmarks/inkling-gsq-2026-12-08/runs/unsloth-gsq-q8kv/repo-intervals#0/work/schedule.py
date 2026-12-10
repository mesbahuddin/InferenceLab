"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals. Returns a sorted list of (start, end)."""
    valid = [(s, e) for s, e in intervals if s < e]
    valid.sort(key=lambda iv: (iv[0], iv[1]))
    out = []
    for s, e in valid:
        if out and s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return sorted free [start, end) gaps inside the window, keeping gaps >= min_len long."""
    if start >= end:
        return []
    clamped = []
    for s, e in merge(busy):
        ns = max(s, start)
        ne = min(e, end)
        if ns < ne:
            clamped.append((ns, ne))
    gaps = []
    cursor = start
    for s, e in clamped:
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        if e > cursor:
            cursor = e
    if end > cursor and end - cursor >= min_len:
        gaps.append((cursor, end))
    return gaps
