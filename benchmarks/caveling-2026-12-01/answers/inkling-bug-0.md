<!-- thinking -->
The user wants me to find the bug in a sliding-window longest substring without repeating characters.

Bug: when c is seen, setting start = seen[c] + 1 can move start too far if seen[c]+1 is less than current start? Actually seen[c] < i always, and we need start to be at least seen[c]+1. The common bug is that start should be max(start, seen[c]+1). Because seen[c] may refer to an occurrence before the current window start? Wait, can seen[c]+1 be less than start? If c was seen inside the current window, seen[c] >= start, so seen[c]+1 > start, fine. But seen[c] can be stale from before the window start? In this algorithm, seen persists across iterations and is not cleaned. If character c appeared earlier in the string before current start (outside window), then when c recurs, seen[c] is the last occurrence. Since c is in current window? Let's analyze.

Standard buggy version: start = max(start, seen[c]+1). The given code sets start = seen[c]+1 unconditionally. If seen[c]+1 < current start, it would move start backwards, invalid. Can seen[c]+1 < start happen? Suppose s = "abba". 
i0 a: seen{a:0}, start0, best1
i1 b: seen{a0,b1}, start0, best2
i2 b: seen[b]=1, start = seen[b]+1 = 2. seen{a0,b2}, best = max(2, i-start+1 = 2-2+1=1) =2. Window should be "bb"? Actually longest "ab" length2. after i2, current substring s[start:i+1] = s[2:3]="b" length1. OK best2.
i3 a: seen[a]=0, start = seen[a]+1 =1. seen{a3,b2}, best=max(2, 3-1+1=3)=3. But window s[1:4]="bba" has repeated b! Actual longest is "ab" length2 (or "ba"). Wrong: returns 3. Bug exactly: start should be max(start, seen[c]+1); setting start to 1 moved window start backward across b (seen[b]=2? Wait current start after i2 was 2, seen[a]+1=1, so start moved from 2 back to 1, including the earlier b at index1? Actually index1 b is before? window from1 includes b at1 and b at2, repeat. Hence wrong).

Need answer concise: explain in two sentences, give corrected function. Need mention standard fix: start = max(start, seen[c]+1), update seen[c]=i after computing length, maybe best computed after window update. Need ensure corrected function correct.

Correct function:
def longest(s):
    seen={}
    start=best=0
    for i,c in enumerate(s):
        if c in seen and seen[c] >= start:
            start = seen[c] + 1
        seen[c] = i
        best = max(best, i-start+1)
    return best

Alternatively start = max(start, seen.get(c, -1)+1). This handles stale. Use that. Need two sentences explanation. Final should have explanation exactly two sentences perhaps plus code. Ensure not more than two sentences? User says explain it in two sentences and give corrected function. We can have two explanation sentences then code. That's fine.

Need no extra hidden. Final.

<!-- answer -->
The bug is that `start = seen[c] + 1` can move `start` backward past the current window when `seen[c]` is stale/older than the current `start`, keeping a duplicate inside the window (e.g. `"abba"`). The window start must never move left, so it should be `max(start, seen[c] + 1)`.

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
