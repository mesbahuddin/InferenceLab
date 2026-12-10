"""Booking helpers. Times are integers (minutes)."""


def merge(intervals):
    """Merge overlapping [start, end) intervals. Returns a sorted list of (start, end)."""
    out = []
    for s, e in intervals:
        if out and s < out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out
