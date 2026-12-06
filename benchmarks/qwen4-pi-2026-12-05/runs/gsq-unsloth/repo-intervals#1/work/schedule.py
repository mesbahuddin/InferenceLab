"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals. Returns a sorted list of (start, end).

    Empty intervals (start >= end) are dropped. Touching intervals are merged.
    """
    # Filter out empty intervals and sort by start
    filtered = [(s, e) for s, e in intervals if s < e]
    if not filtered:
        return []
    filtered.sort()

    out = []
    for s, e in filtered:
        if out and s <= out[-1][1]:  # overlap or touching -> merge
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Return free [start, end) gaps within the window [start, end).

    busy is a list of (start, end) intervals in any order. They may overlap
    and may extend outside the window. Returns a sorted list of (start, end)
    tuples representing the free gaps, keeping only gaps at least min_len long.
    """
    if end <= start:
        return []

    # Merge and clip busy intervals to the window
    merged = merge(busy)

    # Clip to [start, end) and filter empty
    clipped = []
    for s, e in merged:
        cs = max(s, start)
        ce = min(e, end)
        if cs < ce:
            clipped.append((cs, ce))

    # Find gaps between clipped busy intervals
    gaps = []
    prev_end = start
    for s, e in clipped:
        if prev_end < s:
            gap = (prev_end, s)
            if gap[1] - gap[0] >= min_len:
                gaps.append(gap)
        prev_end = max(prev_end, e)
    # Gap after the last busy interval
    if prev_end < end:
        gap = (prev_end, end)
        if gap[1] - gap[0] >= min_len:
            gaps.append(gap)

    return gaps
