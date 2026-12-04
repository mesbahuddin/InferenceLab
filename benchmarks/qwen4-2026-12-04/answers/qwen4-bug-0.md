<!-- thinking -->
The bug: when a repeated character is found, `start = seen[c] + 1` can move `start` backwards if `seen[c] + 1` is less than the current `start`. Wait, actually seen[c] is always >= ... hmm. Let's think. Actually seen[c] is the last index of c. If c was seen at index j < start... no wait, if c is in seen, then the last occurrence index j. Since start only moves forward, and the window is [start, i-1]. If c appears at index j, and j >= start, then start = j+1 is correct. If j < start, that means... can that happen? The window [start, i-1] contains all characters from start to i-1 with no repeats. If c is in seen with last occurrence j < start, that means c is not in the current window — wait but if j < start then c's last occurrence was before start, so c doesn't appear in the current window. But then why is c in seen? Because it appeared earlier. But then the current character c would be a repeat of nothing in the window... but the code would wrongly move start backwards to j+1 which could be < start, making the window too big and best too large.

Wait, but can that happen? If c appeared at index j < start, then start was set to something > j... start was set to seen[c']+1 for some other char c'. Hmm, let's construct an example. Classic example: "abba".

Trace "abba":
- i=0, c='a': not in seen. seen={a:0}. best=1.
- i=1, c='b': not in seen. seen={a:0,b:1}. best=max(1,1-0+1)=2.
- i=2, c='b': in seen, seen['b']=1, start=2. seen['b']=2. best=max(2, 2-2+1)=2.
- i=3, c='a': in seen, seen['a']=0, start=1. That moves start backwards from 2 to 1! Window would be [1,3] = "bba" which has repeat. seen['a']=3. best=max(2, 3-1+1)=3.

So it returns 3 instead of 2. Bug confirmed: start moves backwards.

Fix: `start = max(start, seen[c] + 1)`.

Two-sentence explanation. Then corrected function. Maybe also mention the standard fix.

Let me write.

Also could mention "pwwkew" or similar. Provide corrected function.

Two sentences: "The bug is that `start = seen[c] + 1` can move the window's left edge backwards: if the previous occurrence of `c` lies before the current window start (i.e., it's outside the window), the assignment shrinks `start` and re-admits characters that were already excluded, so `best` is computed over an invalid window containing repeats (e.g., 'abba' returns 3 instead of 2). Guarding the update with `max` keeps `start` monotonically non-decreasing."

Give corrected function.

<!-- answer -->
## The bug

The line `start = seen[c] + 1` moves the window's left edge **backwards** whenever the last occurrence of `c` lies *before* the current window start — i.e. when `c` was seen long ago but is **not** part of the current window. That re-admits characters already excluded, so `best` gets computed from a window that actually contains repeats. Example: `"abba"` returns 3 (from the bogus window `"bba"` at indices 1–3) instead of the correct 2.

The fix is to make `start` monotonic by taking a `max` with its current value.

## Corrected function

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

Quick check:

| input | output |
|---|---|
| `"abcabcbb"` | 3 |
| `"abba"` | 2 |
| `"pwwkew"` | 3 |
| `""` | 0 |
| `"bbbb"` | 1 |

(The classic sliding-window solution remains O(n) time, O(min(n, alphabet)) space.)
