<thinking>
Simple greedy: iterate, expected char at position p (0-indexed) is 'i' if p even else 'o'. If S[j] != expected, count++ ... standard greedy: we skip characters. Actually greedy: match greedily — walk through S, target pattern; for each char of S, if it matches next expected pattern char, advance pattern. Else insert count++. Let's think: we must keep S as subsequence in order, insert others. Greedy: pos=0 over pattern; for c in S: if pattern[pos]==c: pos+=1; else cnt+=1 ... hmm but that counts insertion only if mismatched? Let's think: we build result; result must alternate i,o,i,o,... S is a subsequence. We want min insertions = len(result) - len(S) where result is the shortest alternating string containing S as subsequence. Greedy: build shortest string; for each char, we need pattern position. Simulate: expected next index parity. If S char matches what's needed, place it. Otherwise, insert a character to fix... Standard approach: count = 0, expected='i'; for c in S: if c==expected: expected = 'o' if expected=='i' else 'i' else: count+=1; expected stays? If we need 'i' but got 'o', we insert 'i' before? Then expected becomes... Actually inserted 'o' then... hmm. Simpler: greedy matching: pattern P = "ioioio...". Find shortest alternating string containing S as subsequence: greedy match S against infinite pattern starting at index 0: for each char, advance index until pattern[idx]==c, increments = idx - current; current=idx+1. Total insertions = total increments. Let's use that.

pattern idx: expected index parity. For char c, if pattern[idx]==c, idx+=1, else idx+=1 and count+=1? Let's just: while pattern[idx] != c: idx+=1; count+=1? No: number of inserted chars before placing c = idx - current_idx... Let's track: we produce positions. Actually the result string is alternating with fixed length. S chars occupy certain positions. The number of insertions = number of positions not filled by S = total length of result - len(S). Result length = (last matched index)+1 where greedy matching gives minimal. So compute greedy minimal index.

Implement: idx=0; for c in S: while ('i' if idx%2==0 else 'o')!=c: idx+=1; idx+=1. Answer = idx - len(S).

That's correct greedy for subsequence of periodic pattern.

Check "ioi": idx0: 'i' matches -> idx1; 'o' matches idx1 -> idx2; 'i' matches -> idx3. Answer 3-3=0? But expected answer is 1. Hmm, length 3 is odd, so result must be even length. So answer = idx - len(S) rounded: if idx odd... wait idx=3 means length 3, but must be even. So answer = (idx adjusted to even) - len(S). Adjust: idx if even else idx+1: 4-3=1. Correct.

"iioo": greedy: i matches idx0 ->1; next need 'o' at idx1, got 'i' -> idx1 doesn't match, idx2 'i' matches -> idx3; need 'o' at 3: 'o' -> idx4; 'o' -> idx4 not 'o', idx5 'o' -> idx6. length 6 - 4 = 2. Correct.

"io": idx=2 -> 2-2=0. Correct.

Also handle if S empty not possible.
</thinking>

**Approach:** The final string must be the alternating pattern `ioioio...`. We greedily match characters of `S` against this pattern as early as possible — this minimizes the total length of the result. The number of inserted characters is (final length − len(S)), and the final length must be even.

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    idx = 0
    for c in s:
        want = 'i' if idx % 2 == 0 else 'o'
        while want != c:
            idx += 1
            want = 'i' if idx % 2 == 0 else 'o'
        idx += 1
    if idx % 2 == 1:
        idx += 1
    print(idx - len(s))

main()
```