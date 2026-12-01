<!-- thinking -->
The user wants me to find bug in longest substring without repeating chars. Need explain in two sentences and corrected function.

Analyze function: classic bug: when char seen, start = seen[c]+1, but if seen[c] is before current start? Actually with monotonic start it should be max(start, seen[c]+1). Because seen[c] could be less than start? Let's examine: start only increases to seen[c]+1. seen[c] stores last index. Since start is at most? Could seen[c]+1 be less than current start? Example s="abba": i0 a seen{0} best1 start0; i1 b best2; i2 b seen1 start2 best1? i2: c b seen1 -> start=2, seen b=2, best=max(2, 2-2+1=1)=2. i3 a seen0 -> start=max? function sets start=1 (seen[a]+1=1), but current start=2. Then best=max(2,3-1+1=3)=3 wrong (substring "bba"? actually length 3 from index1-3 "bba" has repeat b). Bug: start should be max(start, seen[c]+1). Also best update uses i - start +1 after setting start; OK with max.

Need answer concise. Ensure two sentences explanation. Corrected code. Mention seen dict last occurrence. Provide function.

Need not over-explain. Final only.

<!-- answer -->
The bug is that `start` can be moved backward to `seen[c] + 1` even when that is earlier than the current `start`, allowing a length computed from too early a start. It should only move `start` forward to the later of the current `start` and the previous occurrence of `c` plus one.

```python
def longest(s):
    seen = {}
    start = best = 0
    for i, c in enumerate(s):
        if c in seen:
            start = max(start, seen[c] + 1)
        seen[c] = i
        best = max(best, i - start + 1)
    return best
```
