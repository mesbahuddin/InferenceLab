"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping/touching [start, end) intervals.

    Returns a sorted list of (start, end) tuples. Empty intervals
    (start >= end) are dropped. Input may be unsorted and overlapping.
    """
    out = []
    for s, e in sorted(intervals):
        if e <= s:  # empty interval
            continue
        if out and s <= out[-1][1]:  # overlap or touching
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Free [start, end) gaps not covered by busy intervals.

    `busy` may be unsorted, overlapping, and may extend outside the window.
    Returns a sorted list of (s, e) tuples with e > s and e - s >= min_len.
    """
    if end <= start:
        return []
    merged = merge([iv for iv in busy if iv[1] > iv[0]])
    gaps = []
    cursor = start
    for s, e in merged:
        # Clip the busy interval to the window.
        s, e = max(s, start), min(e, end)
        if e <= s:
            continue
        if s > cursor:
            gaps.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        gaps.append((cursor, end))
    return [g for g in gaps if g[1] - g[0] >= min_len]