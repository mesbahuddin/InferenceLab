<thinking>
We need to find minimum insertions so that S becomes a subsequence of "ioioio..." pattern.

Greedy: walk through target pattern "ioio..." and match S greedily; count unmatched characters in S; each unmatched requires one insertion. Answer = len(S) - (number matched greedily).

Let me simulate: pattern index j starting 0 (expects 'i'), i pointer 0. For each char c in S: if c == pattern[j%2], match (count++), j++. Else insertion needed. Answer = number of insertions. But insertions also affect position in the final string... Let's think carefully.

Standard approach: greedy match. We scan S with pointer, and expected position parity in result. Actually think: we need S to be a subsequence of "ioioioio...". Since insertions are the only operation, and we want minimum insertions = len(S) - len(longest common subsequence-ish)? Actually we insert characters to make S a subsequence of the target infinite string T = "ioio...". Minimum insertions = len(S) - max k such that S[0..] can be embedded... hmm, more precisely: we need to insert characters so the result is a prefix-like string of alternating pattern? Wait, the result must satisfy every odd char is 'i' and every even char is 'o'. So the result is exactly T[1..n] for even n, which is a prefix of "ioioio...". S must be a subsequence of that prefix. Minimum number of insertions = len(S) - (length of longest prefix of T containing S as subsequence)? Actually we need to find smallest even n such that S is a subsequence of T[1..n]; answer = n - len(S).

Greedy: greedily match S against T starting at position 1 ('i'). The number of characters of T consumed = position where matching completes. Then round up to even (since matching ends at 'o' required? Actually the greedy will end right after matching last char; the final string length must be even, so if S's last matched character is 'i' at odd position, we need one more 'o'). Answer = max(n, even) - len(S).

Hmm but greedy matching minimizes consumed length, but also need even. Let's compute: greedy match: expected 'i' first. Count matched. The greedy ends at some T position p (1-indexed count of chars consumed). If S's last char matched is 'i' (odd position), then n must be p+1. Otherwise n = p. Then answer = n - len(S).

Wait, is greedy optimal for minimal p? Yes, greedy subsequence matching gives minimal end position. And parity is determined by which char S ends with... Actually the end parity: greedy match of last character c: if c == 'i', it's matched at an odd position, else at even. So n = p if last char is 'o', p+1 if 'i'. So we just need p, the greedy end position.

Simpler: answer = (len(S) - matched) adjusted... Let's just compute greedy.

Let p = 0 (chars consumed from T). For each c in S: expected char at position p+1: 'i' if p is even, 'o' if p is odd. If c == expected, p++. Else, insertion needed here — insert the expected char before consuming c: p becomes p+1 (inserted char), then match c: p becomes p+2? Let's think: we insert expected char at position p+1, then c matches at position p+2 — but c must equal T[p+2]... Actually simpler: count insertions directly. Greedy: iterate through S; maintain "expected next char" = 'i' initially. For each char c in S: if c == expected, advance expected (flip). Else, we need to insert the expected char (making result position), then... hmm, if c != expected, then c doesn't fit at this position, so insert expected char, and now next position expects c's character = flipped expected. If c equals flipped... wait after inserting expected char at current position, the next position expects the other char. c is either expected (mismatch with the other) or the other char. If c is the other char, then c matches. So: insertion count++ and advance expected by 2 (i.e., c matches immediately after inserted char)? Hmm, careful: inserting a char at position p, then c matches at p+1. Let's do simpler: think of it as computing minimal n via greedy matching against T, then answer = n - len(S) rounded.

Let me do: pos = 0 (0-indexed count of characters placed in result so far). For each c in S: target char = 'i' if pos % 2 == 0 else 'o'. If c == target: pos += 1. Else: pos += 1 (insert the target char, c still to be matched... no wait, we could insert target char then c matches next). Hmm, if c != target, we insert target char: pos += 1, then next target is opposite of c... if c == opposite, then c matches at that position: pos += 1. Since only two chars, c is always either target or opposite. So each mismatch adds 2 to pos? That seems wrong: e.g., S = "iioo". Greedy: pos=0, target 'i', c='i' match pos=1. c='i', target 'o' mismatch: insert 'o' -> pos=2, then 'i' matches pos=3. Next c='o', target at pos=3 is 'i', mismatch: insert 'i' -> pos=4, 'o' matches pos=5. Total pos=5, but result must be even: pos=6? Answer = 6-4 = 2. Yes! matches sample 2. But wait — actually in this case after inserting 'o' and matching 'i' at pos 3, we've used 3 chars, but final length must be even, so we add one 'o' at the end: 6-4=2. Correct.

Check sample 1: "ioi": pos=0 'i' match pos=1, 'o' match pos=2, 'i' match pos=3. Last char 'i' at odd position (1-indexed 3), so need pad: pos=4, answer 4-3=1. Correct.

Sample 3: "io": pos=2, answer 0. Correct.

So the greedy: count mismatches m; pos = len(S) + m; if the last consumed... Hmm, let's determine parity. Simpler: answer = pos if pos even else pos+1, minus len(S). Let's verify with the mismatch logic: in the mismatch case we added 2. Let me just simulate directly.

Actually simpler equivalent: number of insertions = m + (1 if last char of S... hmm). Let's just code the greedy directly with pos variable, then n = pos if pos%2==0 else pos+1, answer = n - len(S).

Wait, but is greedy minimal in the mismatch handling? Alternative: instead of inserting target char before c, we could... c must appear at some position. The minimal end position greedy: standard. Let's verify greedy is right: we want minimal p such that S is subsequence of T[1..p]. Greedy gives that. Then adjust parity.

My simulation: for each char, if it matches, pos++, else pos += 2 — but the "+2" case: insert target at position pos+1, c matches at pos+2. That's correct greedy. Yes.

Edge: if the mismatch handling... c can only be 'i' or 'o', so fine.

Let me double-check "ii": pos=0 'i' match pos=1. c='i', target 'o', mismatch: pos=3 (insert 'o', then 'i' at position 3). n = 4, answer 4-2=2. Check: "iioo"? Insert 'o' after first i: "ioi" then need even: "ioio"? that requires... S="ii": insert 'o' between → "ioi", then need 'o' at end → "ioio", which contains S as subsequence with 2 insertions. Can 1 insertion work? Length would be 3, odd. No. So 2. Correct.

Code it.
</thinking>

## Analysis

We need to insert characters into `S` so the result becomes a prefix of `"ioioio..."` (odd positions `i`, even positions `o`) of even length.

Equivalently: find the smallest even `n` such that `S` is a subsequence of `T[1..n]` where `T = "ioioio..."`. The answer is `n - len(S)`.

Greedy subsequence matching gives the minimal end position `pos`:
- Scan `S`, keeping `pos` = number of result characters placed so far.
- Expected char at next position is `'i'` if `pos` is even, else `'o'`.
- If the current char matches, consume it (`pos += 1`).
- Otherwise, we must insert the expected char at that spot (`pos += 1`), and then the current char matches at the next spot (`pos += 1`) since it must be the opposite character.

Finally round `pos` up to even (if `S` ends with `'i'` matched at odd position, one more `'o'` is needed).

Verification with samples:
- `"ioi"`: all match → pos=3 → even → 4 → answer 4−3 = 1 ✓
- `"iioo"`: i match(1), i mismatch(→3), o mismatch... pos=5 → even → 6 → answer 6−4 = 2 ✓
- `"io"`: pos=2 → answer 0 ✓

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    pos = 0
    for c in s:
        target = 'i' if pos % 2 == 0 else 'o'
        if c == target:
            pos += 1
        else:
            # insert target char here, then c matches at the next position
            pos += 2
    if pos % 2 != 0:
        pos += 1
    print(pos - len(s))

main()
```