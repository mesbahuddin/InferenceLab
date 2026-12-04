<!-- thinking -->
The user wants me to find a bug in the `longest` function that computes the length of the longest substring without repeating characters.

Let me analyze the function:

```python
def longest(s):
    seen = {}
    start = best = 0
    for i, c in enumerate(s):
        if c in seen:
            start = seen[c] + 1
        seen[c] = i
        best = max(best, i - start + 1)
    return best
```

Let me think about what's wrong here. The sliding window approach is:
- `start` marks the beginning of the current window
- `seen` tracks the last index where each character was seen
- When we encounter a repeated character, we move `start` to `seen[c] + 1`

The bug: When `start = seen[c] + 1` is set, `start` could move *backward* if `seen[c] + 1 < start`. For example, consider the string "abba":

- i=0, c='a': seen={'a':0}, start=0, best=1
- i=1, c='b': seen={'a':0,'b':1}, start=0, best=2
- i=2, c='b': seen[c]=1, so start = 1+1 = 2. seen={'a':0,'b':2}, best=max(2, 2-2+1)=max(2,1)=2
- i=3, c='a': seen[c]=0, so start = 0+1 = 1. This moves start BACK to 1! seen={'a':3,'b':2}, best=max(2, 3-1+1)=max(2,3)=3

But the correct answer for "abba" is 2 (substring "ab" or "ba"). The bug is that `start` can move backwards because `seen[c] + 1` might be less than the current `start`. We need to use `start = max(start, seen[c] + 1)` to ensure start never moves backward.

Let me verify: for "abba" with the fix:
- i=0, c='a': start=0, best=1
- i=1, c='b': start=0, best=2
- i=2, c='b': seen['b']=1, start=max(0, 2)=2, best=max(2, 1)=2
- i=3, c='a': seen['a']=0, start=max(2, 1)=2, best=max(2, 2)=2

Correct answer is 2. 

So the fix is: `start = max(start, seen[c] + 1)`

Let me write the corrected function.


<!-- answer -->
## Bug Explanation

When a repeated character is found, `start = seen[c] + 1` can move the window start **backward** (e.g., in `"abba"`, seeing `'a'` at index 3 sets `start` to 1, undoing the earlier advance to 2). The fix is to use `max(start, seen[c] + 1)` so the window start only ever moves forward.

## Corrected Function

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

**Walk-through of `"abba"` (the failing case):**

| i | c | seen[c] | start (old) | start (new) | best |
|---|---|---------|-------------|-------------|------|
| 0 | a | – | 0 | 0 | 1 |
| 1 | b | – | 0 | 0 | 2 |
| 2 | b | 1 | 0 | **2** | 2 |
| 3 | a | 0 | 2 | **2** ← not 1! | 2 |

The old code would set `start = 0+1 = 1` on the last step, giving `best = 3` (wrong). With `max`, `start` stays at 2, and the answer correctly returns **2**.
