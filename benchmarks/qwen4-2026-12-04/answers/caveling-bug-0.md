<!-- thinking -->
The user wants me to find bug in longest substring without repeating chars. Need explain in two sentences and corrected function.

Analyze function: classic bug: when char seen, start = seen[c]+1, but if seen[c] is before current start? Actually with monotonic start it should be max(start, seen[c]+1). Because seen[c] could be less than start? Let's examine: start only increases to seen[c]+1. seen[c] stores last index. Since start is at most? Could seen[c]+1 be less than current start? Example s="abba": i0 a seen{0} best1 start0; i1 b best2; i2 b seen1 start2 best1? i=2 c b in seen start=2, best=max(2,1)=2; i3 a in seen seen[a]=0, start=1 (seen[c]+1=1) which is less than current start 2! best=max(2,3)=3 (substring indices1..3 "bba" invalid length 3). So bug: start can move backward; must set start = max(start, seen[c]+1). Also update seen[c]=i even if? fine.

Need corrected function. Provide concise. Ensure exactly two sentences explanation? User says explain it in two sentences. We can do two sentences then code. Need not over-explain. Ensure final answer has two sentences explanation maybe before code. Code not sentences. Good.

Final: "The bug is that start is overwritten with seen[c] + 1 even when that index is already before the current window start, moving the window backward and letting a repeated character be counted again. It must only move forward: start = max(start, seen[c] + 1)." Then code.

Code:
def longest(s):
    seen = {}
    start = best = 0
    for i,c in enumerate(s):
        if c in seen and seen[c] >= start:
            start = seen[c] + 1
        seen[c] = i
        best = max(best, i-start+1)
    return best

Alternatively start = max(start, seen.get(c,-1)+1); seen[c]=i. Simpler:
def longest(s):
    seen={}
    start=best=0
    for i,c in enumerate(s):
        if c in seen:
            start = max(start, seen[c]+1)
        seen[c]=i
        best=max(best,i-start+1)
    return best
This is correct. Need check when c seen before start: max keeps start, good. seen[c]=i updates.

Need final only.

<!-- answer -->
The bug is that `start` is overwritten with `seen[c] + 1` even when that is behind the current window, moving the start backward and recounting invalid characters. It should only move forward: `start = max(start, seen[c] + 1)`.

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
