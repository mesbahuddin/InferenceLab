<thinking>
We need to find minimum insertions. The result string must be "ioioio...". S is a subsequence of the result. So we need to find the shortest string of form (io)*k that contains S as a subsequence. Answer = length - len(S).

Compute greedily: scan S, matching expected pattern. Let's compute: result string T of length 2m. We want minimal 2m such that S is a subsequence of T where T = "io"*m. Greedy matching: pointer j over T positions... Actually simply simulate: for T = "ioio...", greedily match characters of S into T. The number of characters consumed in T = position index. Let's simulate with index p starting at 0 (position in T), and for each char c in S, advance p until T[p] == c. Then p increments. At end, answer = p - len(S).

Implement: i = 0, j = 0; for c in S: while True: ch = "io"[j % 2]; if ch == c: j += 1; break; j += 1. Then answer = j - len(S).

Check "iioo": S = i,i,o,o. Start j=0. c='i': T[0]='i' match, j=1. c='i': T[1]='o' no, j=2; T[0]='i' match, j=3. c='o': T[3-... wait j=2 -> T[2]='i' no, j=3 -> T[1]='o' match, j=4. c='o': j=4 -> 'i' no, j=5 -> 'o' match, j=6. Answer = 6-4 = 2. Correct.

"ioi": i -> j=1; o -> j=2; i -> j=3. Answer = 3-3=0? Hmm, that's wrong; expected 1. Wait "ioi" length 3, matched into "ioi" exactly which isn't valid because length must be even. The result length must be even: 2m. So we need ceil... j=3 → we need round up to even: 4. Answer = 4 - 3 = 1. Yes, so answer = (j rounded up to even) - len(S).

Check "io": j=2, even, answer 0. Correct.

"iioo": j=6 even, answer 2. Correct.

Edge: "o": S='o', j: T[0]='i' no, j=1 -> 'o' match, j=2. Answer 2-1 = 1. Correct ("oi").

So answer = ((j+1)//2)*2 - len(S).

Read S from stdin.
</thinking>

```python
import sys

def main():
    S = sys.stdin.readline().strip()
    n = len(S)
    j = 0
    for c in S:
        while True:
            if "io"[j % 2] == c:
                j += 1
                break
            j += 1
    if j % 2 == 1:
        j += 1
    print(j - n)

main()
```