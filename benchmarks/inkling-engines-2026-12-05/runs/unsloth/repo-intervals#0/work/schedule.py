"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals. Returns a sorted list of (start, end)."""
    out = []
    for s, e in sorted(intervals, key=lambda iv: (iv[0], iv[1])):
        if s >= e:
            continue
        if out and s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return sorted list of free [start, end) gaps inside [start, end)."""
    clipped = []
    for s, e in busy:
        if s >= e:
            continue
        cs, ce = max(s, start), min(e, end)
        if cs < ce:
            clipped.append((cs, ce))
    merged = merge(clipped)
    gaps = []
    cursor = start
    for s, e in merged:
        if s > cursor:
            if s - cursor >= min_len:
                gaps.append((cursor, s))
        if e > cursor:
            cursor = e
    if end > cursor:
        if end - cursor >= min_len:
            gaps.append((cursor, end))
    return gaps
