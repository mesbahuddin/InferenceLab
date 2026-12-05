<thinking>
Simple stack approach: iterate over characters, push onto stack; if stack ends with "WA", replace with "AC" (pop two, push 'A','C'). Wait — careful: replacing leftmost occurrence repeatedly. Using a stack from left, when we encounter 'A' after 'W'... Actually standard approach: build result list; for each char c, append; if last two are 'W','A', replace them with 'A','C'. This yields the same result as repeatedly replacing leftmost.

Let's verify with "WWA": stack: W; W; A -> last two W,A -> replace with AC => W, A, C = "WAC". Continue: no more chars. Result "WAC" but expected "ACC". Hmm, because after replacing, "WAC" still contains WA at position 1... but that WA's W was already on the stack. Hmm, the stack approach: after we produce "WAC", the W at index 0 followed by A at index 1 forms "WA" — but that wasn't detected because we only check when adding new char.

Better approach: check after replacement. When we pop 'W','A' and push 'A','C', the new 'A' could combine with the preceding element. If preceding element is 'W', then we have "WAC" -> "WA" at positions 0,1. So we need to check: after pushing 'A', if the element before it is 'W', replace again. Effectively process: while stack ends with 'W','A' pop and push 'A','C'... Let's think in terms of: we process each new char c, push it, then while the stack's last two are 'W','A', we pop them and push 'A','C' — but then the new 'A' at position len-2, the char before might be 'W' making "WA" again with the 'A' just pushed? No wait, we push 'A' then 'C' — 'C' is last. Then the check "last two are W,A" would look at positions len-2 ('A') and len-1 ('C') = "AC", not "WA". So the loop terminates but the leftmost WA "WA" + "C" ... hmm.

Let's reconsider: In "WWA" case, real answer "ACC". The replacement process: leftmost occurrence replaced. Let's think about which occurrences get replaced. The correct approach: a 'W' followed by an 'A' where... Let's think of it as: process from right? Or think about the stack approach differently.

Alternative: Note "WAC": the WA at index 0,1 gets replaced giving "ACC". So after producing "WAC" from stack, we should detect that the newly-pushed 'A' creates "WA" with the preceding char... Actually after replacing WA (indices 1,2) with AC, we get W,A,C. Now check: stack[-2:], stack[-1] ... The new configuration: index 0 = 'W', index 1 = 'A' — that's WA. So we need to re-check the beginning of the replaced region.

Better: think of it as: when we push 'A' and stack top is 'W', we produce "AC" in place, but then the 'A' we produce might combine with the character before the 'W'. So effectively: keep a counter of consecutive W's? Let's think: consider stack; if stack ends with 'W','A' — pop 'A','W', push 'A','C', then check if stack ends with 'W' now? Hmm, in "WWA": stack = [W, W, A]. Last two: W,A. Pop them → [W], push A, C → [W, A, C]. Now check: last two are A,C, not WA. But actual WA exists at index 0,1. So we should instead check: after the replacement, the 'A' pushed at position len-1 of the shortened stack... hmm.

Let's think more carefully with the semantics. Replacing leftmost: essentially the transformation is a string rewrite system: WA → AC. This is like a "chip-firing"/confluence? Let's just think about the result directly.

Alternative approach: process the string and use a stack where the invariant is that the stack content contains no "WA". When we push a new character c:
- If c == 'A' and stack top is 'W': we create "WA" which must be reduced. Reduce it: pop W, push A, then push C? Result: ...W A C where the A is at the position of the popped W. But then the character before could be 'W', forming "WA" again with the new A. So after popping W and pushing A (in W's position), check if the new stack ends with 'W','A' — yes if the char before the original W was 'W'. So loop: while stack non-empty and stack[-1]=='W' and next char is 'A'... hmm, but we just pushed 'A' then 'C'.

Let me restructure: think of it as a stack where we reduce greedily. When we push 'A':
- If top is 'W': replace top 'W' with... hmm, WA→AC, so W at position i, A at i+1 becomes A at i, C at i+1. So we pop the W, push A at that position. Now we need to check if the new 'A' at position i together with stack[-1] (which was before the W) forms "WA". If stack[-1]=='W' and this new 'A' — yes. So we repeat: pop that W, push A, etc. This is a chain of W's: "WWA" → pop A? Let's do it: stack = [W, W], pushing A: top is W, so replace: we pop the last W, push A → [W, A], then C → but wait, we need the A to be at position i (where the W was) and C at position i+1. Then check again: stack now [W, A, C]? Hmm, but then W at 0, A at 1 is "WA" which must reduce again → pop W, push A → [A, A, C], then C... Hmm, so after reducing WA→AC, the C is at position 1. So stack [W,A] becomes [A, C] with the A replacing the W and C replacing the A. Then check for new WA: stack[-2:]? The C at end. Then check pair (stack[-3]? no). Actually after replacement the last char is C which never starts WA. So the only remaining possibility is the A we just created combining with the preceding W. So check: if stack has at least 2 elements after popping? Let me formalize:

Process: for each char c:
  stack.append(c)
  then reduce: while stack has >= 2 elements and stack[-2]=='W' and stack[-1]=='A': we need to convert. But the conversion puts A at position of W and C at end. So: pop 'A', pop 'W', push 'A', push 'C'. Now stack[-1] = 'C'. Now to check if new WA formed, we need to look at positions len-2 ('A') and len-1 ('C') — no. But the A at position len-2 with W at len-3 forms WA. So the loop condition should be: while len>=2 and ... hmm, we should check the pair (stack[-3], stack[-2]) after the replacement? But before the replacement, the check on (stack[-2], stack[-1]) = (W, A) triggers. After replacement, we need to re-check pair at (len-3, len-2) which is (stack[-3], stack[-2]).

Simpler: maintain the invariant that we always reduce fully. Alternative: instead of pushing 'A','C' after a match, think of pushing just 'A' (the C will be pushed later? no).

Hmm, let's think again. Alternative cleaner approach: think about the reduction as: WA → AC. Note that C is inert (never part of a WA). So effectively, the process on a string: the result is determined.

Let's think differently: process from the right end. Hmm.

Actually let's reconsider the stack approach where we treat it as: after each character appended, repeatedly reduce the last two if they're WA, and this is done in a while loop where after reduction we check... Let's just simulate a proper stack: The stack holds a string with no "WA" substring. When appending c:

- new_stack = stack + [c]
- Now while "WA" appears at the end region... Actually since stack has no WA, the only new occurrence must involve position of c, i.e., positions (len-2, len-1): stack[-1]=='W' and c=='A'. Then reduce: that gives stack[:-1] + "AC". Now the new string is stack[:-1] + "AC". Does it contain WA? The only new adjacency is between stack[:-1]'s last char and 'A'. stack[:-1] has no WA. So if stack[-2]=='W' (when len(stack)>=2 and stack[-2]=='W'... wait stack[:-1] last char is stack[-2]), then we get "WA" again at positions (len-3, len-2). Then reduce again: remove that W... 

Hmm, this becomes a chain: essentially a run of W's followed by A: "W^k A". Reduce leftmost: W A → at position 0..1 becomes AC, giving "AC W^{k-1} A". Hmm wait, leftmost WA in "W^k A" is at index 0,1 (if k>=2, indices 0..k-1 are W, index k is A; WA occurs at index k-1, k only! since W at 0..k-2 followed by W, not A). Right! "WWA": the only WA is at index 1,2. So reduce: W W A → W A C. Then WA at 0,1 → A C C. Result "ACC". Good.

So for a run W^k followed by A: the chain reduces from the rightmost WA leftward. Let's derive: "W^k A" → the reduction: each reduction of "WA" at the end turns the last W into A then C. Result eventually "ACC...C"? Let's compute k=1: "WA" → "AC". k=2: "WWA"→"WAC"→"ACC". k=3: "WWWA" → "WWAC" → "WACC" → "ACCC". So result: "AC" + "C"*(k-1) = A followed by k C's. Total length k+1 preserved. Good.

So the stack approach: when we push 'A' and the stack ends with a run of W's, we should collapse that run: pop the run of W's (say k of them, plus any... well just the W's immediately before), and push 'A' followed by k C's? Let's check: stack ends with W^{k} then we push A → total "W^k A" → result "A C^k"? For k=1: "WA" → "AC" = A + 1 C. k=2: "WWA" → "ACC" = A + 2 C. Yes! Result is 'A' followed by k C's, length k+1.

But careful: the stack's invariant "no WA" is maintained, and preceding character before the W-run is not W (by maximality of the run) so no further reduction needed. Also preceding char could be... it can't be W since we take maximal run. It could be 'A'? "AA" — no WA. Fine. What if preceding is 'C' or other letters — fine.

Wait but also we need to handle the case where the stack contains a WA... it can't, by invariant.

So algorithm:
```
stack = []
for c in s:
    if c == 'A' and stack and stack[-1] == 'W':
        # pop maximal run of W's
        k = 0
        while stack and stack[-1] == 'W':
            stack.pop()
            k += 1
        stack.append('A')
        stack.extend('C'*k)
    else:
        stack.append(c)
print(''.join(stack))
```
Wait, but there's a subtlety: after popping the W-run and pushing 'A', the character before might be 'W'? No, we popped the maximal run, so stack[-1] != 'W' (or stack empty). Good.

Hmm, but is the greedy stack approach correct in general? Consider "WAWA": stack: W; then A with top W: k=1, pop W, push A, push C → [A, C]; then W → [A,C,W]; then A with top W: k=1 → pop, push A, C → [A,C,A,C] = "ACAC". Let's verify by direct simulation: "WAWA": leftmost WA at 0,1 → "ACWA"; then WA at 2,3 → "ACAC". ✓.

Consider "WWAA": stack: W,W; A: top W, run k=2 → pop both, push A, C, C → [A,C,C]; then A: top is C, not W → append → [A,C,C,A] = "ACCA". Direct: "WWAA" → leftmost WA at 1,2 → "WACA"? Wait replacing positions 1,2 (W,A) with A,C gives W A C A = "WACA". Then WA at 0,1 → A C C A = "ACCA". ✓.

Consider "WACWA" sample: W; A → k=1: [A,C]; C → [A,C,C]; W → [A,C,C,W]; A → k=1: [A,C,C,A,C] = "ACCAC" ✓.

Consider "WWWWW" → all W's → "WWWWW" ✓.

Now performance: total operations O(n) amortized since each character pushed once and popped once. Fine for 3e5.

Edge: reading input — use input().strip().

Let me write the code efficiently:

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    out = []
    for c in s:
        if c == 'A' and out and out[-1] == 'W':
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            out.append('A')
            out.append('C' * k)
        else:
            out.append(c)
    sys.stdout.write(''.join(out) + '\n')

main()
```

That's O(n). Good.

One consideration: reading input might have trailing whitespace/newline; strip handles it. But what if the input contains only the string on one line — fine.

Actually could use sys.stdin.read().strip() to be safe.
</thinking>

## Approach

Key observation: `C` is "inert" — it can never be part of a `WA` substring, and after replacing `WA` with `AC` the newly created characters only matter as `A` possibly forming a new `WA` with a preceding `W`.

So I maintain a stack (as a list) that always contains **no** `WA` substring:

- Append each character normally.
- If the character is `A` and the stack top is `W`, then a chain reaction starts: a maximal run of `k` W's followed by `A` reduces completely to `A` followed by `k` C's.
  - Reasoning: `W^k A` → leftmost `WA` is at the end → `W^{k-1} A C` → ... → `A C^k`.
  - E.g. `WA`→`AC`, `WWA`→`ACC`, `WWWA`→`ACCC`.
  - After popping the maximal run of W's, the new top is not `W`, so no further reduction is needed (invariant preserved).

Each character is pushed once and popped at most once, so the total work is O(n), which handles |S| up to 3·10⁵ easily.

Verification with samples:
- `WACWA`: W → (A after W) AC → C → W → (A after W) AC ⇒ `ACCAC` ✓
- `WWA`: W,W → A triggers k=2 ⇒ `ACC` ✓
- `WWWWW`: no `A` ⇒ `WWWWW` ✓

```python
import sys

def main():
    s = sys.stdin.read().strip()
    out = []
    append = out.append
    pop = out.pop
    for c in s:
        if c == 'A' and out and out[-1] == 'W':
            k = 0
            while out and out[-1] == 'W':
                pop()
                k += 1
            append('A')
            append('C' * k)
        else:
            append(c)
    sys.stdout.write(''.join(out) + '\n')

main()
```