<thinking>
We need minimum insertions so that resulting string matches pattern "ioioio...". Greedy: iterate through S, expected character at position j (0-indexed in target: 'i' if even, 'o' if odd). Keep pointer to target pattern; go through S characters; if S[k] equals current expected, advance; else insert one (which makes expected change... ). Standard solution: count number of insertions = greedily match.

Let me think: result string T of form ioio...  with length 2n, and S is a subsequence. Minimum number of characters = 2n - len(S), minimized n such that S is a subsequence of "ioioio...". So find minimum n such that S is subsequence of P = ("io")*n. Equivalently greedily match: walk through S, positions in pattern; for each char, find next position in pattern with that char starting from current pointer. Greedy works. Answer = pointer - len(S) where pointer is total consumed pattern length.

Implementation: idx=0 (pattern position). For c in S: if idx%2==0 and c=='i': idx+=1 elif idx%2==1 and c=='o': idx+=1 else: idx+=1 (insert). Actually if mismatch, we must insert a character into S at that point, meaning pattern position advances without consuming S char — that is idx += 1. Then check the next pattern position matches c... Hmm, careful: after inserting, the inserted char fills pattern position idx, and then S char c must match position idx+1. So if mismatch, we do idx += 2? Let's think: expected pattern position idx. If S[k] != pattern[idx], we insert a character at that position — that inserted char must equal pattern[idx]? Wait insertion means we insert a character into S. The inserted character can be anything, so it fills pattern[idx], then c must match pattern[idx+1] — but pattern[idx+1] is the opposite of pattern[idx]. Alternatively, c could match pattern[idx]... but c != pattern[idx] by assumption. So insert 1 char: idx += 2, then consume c at position idx, idx += 1. Hmm, but if c == pattern[idx+1], then yes.

Let's just simulate: total answer counts insertions. Simpler greedy: iterate over S, maintain expected = 'i' initially, cnt = 0. For each c: if c == expected: advance expected; else: cnt += 1, expected = the other? Let's check: if c != expected, we insert expected's complement? Hmm.

Let's do pattern position approach properly.

pos = 0 (index in infinite pattern "ioio..."). cnt = 0. For c in S: while True: if pattern[pos] == c: pos += 1; break else: cnt += 1; pos += 1. But that could overcount? Let's test "iioo": pattern i o i o...
- c='i': pattern[0]='i' match, pos=1.
- c='i': pattern[1]='o' no → cnt=1, pos=2. pattern[2]='i' match → pos=3. Hmm that's the loop; in the code above I'd need the loop.
- c='o': pattern[3]='o' match pos=4.
- c='o': pattern[4]='i' no → cnt=2, pos=5; pattern[5]='o' match pos=6.
Total cnt=2. Correct.

"ioi": i match pos1; o match pos2; i match pos3 → cnt 0. But expected answer is 1? Wait "ioi" length 3, need even. Hmm, minimum n such that S is subsequence of ("io")*n: "ioi" requires n=2, length 4, so insertions = 4-3 = 1. So answer = pos - len(S) = 3 - 3 = 0? That's wrong. Hmm.

The relation: answer = final length - len(S), where final length = pos (pattern consumed). For "ioi", pos=3, len=3 → 0. But correct is 1. Because the pattern must end at an even position? Actually the final string length must be even: pattern positions consumed = pos, so final string length must be a multiple of 2? No — the final string is ("io")*n, so its length is even, and positions consumed by greedy matching might not be even. So we need to extend pos to the next even number.

Actually if the last consumed char is 'i' at odd index... Let's reconsider: after matching all chars, we need the string to end at an even position. If pos is odd, add 1 (insertion). For "ioi": pos=3, odd → pos=4, insertions = 4-3 = 1. Correct.

But wait, in the greedy, mismatches count as insertions already. Let's compute insertions = pos_final - len(S) where pos_final is even. For "iioo": pos=6, len=4 → 2. Correct. For "io": pos=2, len=2 → 0. Correct.

Hmm, but is greedy minimal? Greedy subsequence matching is minimal in terms of pattern length consumed. Yes.

But careful with the mismatch insertion counting: in the loop, each mismatch advances pos by 1 which is a pattern char inserted... Actually total insertions = pos_final - len(S) automatically covers everything. So no need for cnt separately. Just:

pos = 0
for c in S:
    while pattern(pos) != c: pos += 1
    pos += 1
if pos % 2: pos += 1
print(pos - len(S))

Check "ioi": pos ends 3 → 4 - 3 = 1. ✓

Check "i": pos: pattern[0]='i' match, pos=1; odd → 2; 2-1=1. Correct: need "io", insert 1.

Check "o": pattern[0]='i' mismatch → pos=1; pattern[1]='o' match → pos=2; even, 2-1=1. Correct.

Check "oo": first 'o' → pos=1 then match at pos1 → pos=2. second 'o': pattern[2]='i' no → pos=3; pattern[3]='o' yes → pos=4. 4-2=2. Indeed "oo" → need "ioio"? subsequence of ioio with length 4? minimum n: "o" needs pos... "oo" as subsequence of "ioio" yes n=2 → 4-2=2. Could n=1 ("io")? "oo" not subsequence. So 2. ✓

Also alternative known solution: answer = count of positions where... whatever, ours works.

Edge: greedy while loop may go far? Max pos ~ 200, fine.
</thinking>

**Solution approach**

The final string must be `"ioio...io"` of some length `2n`, and `S` must appear as a subsequence of it. So we want the smallest such string.

Greedily match `S` against the infinite pattern `i o i o ...`, always taking the earliest possible match (standard minimal subsequence embedding). After consuming all of `S` at pattern position `pos`, the resulting length must be even, so if `pos` is odd we append one more character. The answer is `pos - len(S)`.

Verification with samples:
- `ioi` → matched fully at pos 3 (odd) → 4 - 3 = 1 ✓
- `iioo` → `i`@0, `i`@2, `o`@3, `o`@5 → pos 6 → 6 - 4 = 2 ✓
- `io` → pos 2 → 2 - 2 = 0 ✓

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    pos = 0
    for c in s:
        # advance to next position in pattern "ioio..." that matches c
        while (pos % 2 == 0 and c != 'i') or (pos % 2 == 1 and c != 'o'):
            pos += 1
        pos += 1
    if pos % 2 == 1:
        pos += 1
    print(pos - len(s))

main()
```