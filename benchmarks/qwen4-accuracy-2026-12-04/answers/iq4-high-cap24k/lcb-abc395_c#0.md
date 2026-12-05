<thinking>
Simple: sliding window with two pointers or track last occurrence.

For each i, if A[i] appeared at j previously, answer candidate = i - j. Take min.

Actually the shortest subarray containing a repeated value: for each i, distance to previous occurrence of same value. That's minimal window where value repeats... yes, window [j..i] has length i-j+1. Minimum over all.

Wait but a repeated value means occurring multiple times — so any window containing two equal values. The minimal such window is determined by consecutive occurrences of the same value: for positions j < i with A[j]==A[i], minimal is consecutive occurrences. So answer = min(i - j) over consecutive duplicates, +1.

Code it.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    last = {}
    best = -1
    for i, v in enumerate(a):
        if v in last:
            d = i - last[v]
            if best == -1 or d < best:
                best = d
        last[v] = i
    print(best + 1 if best != -1 else -1)

main()
```