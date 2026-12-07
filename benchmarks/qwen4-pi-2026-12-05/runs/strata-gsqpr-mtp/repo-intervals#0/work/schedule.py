"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals.

    Returns a sorted list of (start, end) tuples.
    Empty intervals (start >= end) are dropped.
    Touching intervals (one ends exactly where the next starts) are merged.
    """
    # Drop empty intervals and sort by start
    valid = [(s, e) for s, e in intervals if s < e]
    valid.sort()

    out = []
    for s, e in valid:
        if out and s <= out[-1][1]:  # overlap or touching
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(busy, start, end, min_len=0):
    """Find free [start, end) gaps inside the window [start, end).

    Args:
        busy: list of (start, end) intervals in any order; may overlap
              and may extend outside the window.
        start: start of the window.
        end: end of the window.
        min_len: minimum gap length to include (default 0).

    Returns:
        Sorted list of (start, end) tuples representing free gaps
        that are at least min_len long.
    """
    if start >= end:
        return []

    # Merge busy intervals, clamped to the window
    merged = merge(busy)

    gaps = []
    cursor = start
    for b_start, b_end in merged:
        # Only consider busy intervals that intersect the window
        if b_end <= start:
            continue
        if b_start >= end:
            break

        # Clamp to window
        clamped_start = max(b_start, start)
        clamped_end = min(b_end, end)

        # Gap before this busy interval
        if clamped_start > cursor:
            gap_len = clamped_start - cursor
            if gap_len >= min_len:
                gaps.append((cursor, clamped_start))

        # Move cursor past this busy interval
        cursor = max(cursor, clamped_end)

    # Remaining gap at the end
    if cursor < end:
        gap_len = end - cursor
        if gap_len >= min_len:
            gaps.append((cursor, end))

    return gaps
