<thinking>
We need minimum insertions so that resulting string matches pattern "ioioio...". Greedy: iterate through S, maintain expected position parity. Actually classic: we want to match S as a subsequence of "ioio..." — insertions count = len(S) + (needed insertions)... Let's think: we insert characters into S to get target string of even length where odd positions are 'i' and even are 'o'. Equivalent: find longest subsequence of S that matches a prefix-aligned pattern? Not exactly prefix — the target string is "ioioio...". The resulting string must equal the full pattern of its length. Since we can only insert, S must be a subsequence of the pattern "ioioio..." of length n+insertions. So we need minimum k such that S is a subsequence of the pattern string of length k where pattern = "io" repeated k/2 times, and k >= len(S).

To find: greedily match S against pattern from start. The greedy matching gives minimal k such that S is subsequence. But is greedy optimal? For subsequence matching into a fixed target, greedy from the start gives minimal prefix of target containing S as subsequence. Yes.

Greedy: pos = 0; for each char c in S: find next index in pattern (starting from pos) with pattern[idx]==c; pos = idx+1. Pattern infinite: pattern[i] = 'i' if i%2==0 else 'o'.

For c=='i': if pos even, idx=pos; else idx=pos+1. pos=idx+1.
For c=='o': if pos odd, idx=pos; else idx=pos+1. pos=idx+1.

Then k = pos rounded up to even. Answer = k - len(S).

Check "ioi": pos=0, 'i' -> idx 0, pos=1. 'o' -> pos odd, idx=1, pos=2. 'i' -> pos even, idx=2, pos=3. k=4, answer=4-3=1. ✓

"iioo": 'i' pos=0 -> pos=1. 'i': pos odd -> idx=2, pos=3. 'o': pos odd -> idx=3, pos=4. 'o': pos even -> idx=5, pos=6. k=6, answer=6-4=2 ✓

"io": pos=2, k=2, answer 0 ✓

Good.
</thinking>

**Analysis**

The final string must be exactly `"ioioio..."` (pattern: even indices `'i'`, odd indices `'o'`) of some even length `k`. Since we only insert characters, `S` must be a subsequence of that pattern.

Greedy matching of `S` against the pattern from the left gives the smallest prefix of the pattern containing `S` as a subsequence. Then round up the matched length to an even number `k`, and the answer is `k - len(S)`.

```python
import sys

def main():
    S = sys.stdin.readline().strip()
    pos = 0  # next index in the pattern to consider
    for c in S:
        if c == 'i':
            # 'i' occurs at even indices
            if pos % 2 == 0:
                idx = pos
            else:
                idx = pos + 1
            pos = idx + 1
        else:
            # 'o' occurs at odd indices
            if pos % 2 == 1:
                idx = pos
            else:
                idx = pos + 1
            pos = idx + 1
    if pos % 2 != 0:
        pos += 1
    print(pos - len(S))

main()
```