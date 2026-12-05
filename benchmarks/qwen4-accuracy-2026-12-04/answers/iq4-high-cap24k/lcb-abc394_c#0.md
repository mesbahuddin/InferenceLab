<thinking>
Simple stack approach: iterate, maintain result stack. For each char, if char == 'A' and stack top is 'W', pop and push 'A','C'. Actually replace "WA" with "AC": so push 'A' then 'C'.

Let me write it.

Note: after pushing "AC", next char... standard stack works since we process left to right and leftmost occurrence. Actually careful: when we replace, the resulting 'A' 'C' — could a new WA be formed with previous characters? Previous char could be 'W', and we push 'A' — so "W" + "A" forms WA at earlier position, which would have been processed earlier... Hmm, but leftmost occurrence rule: e.g. "WWA": process W, W, then A: top is W, pop → stack ["W"], then push A → but now stack top W and A adjacent forming WA at position 0, which is leftmost. But our stack method would push A and C giving "WAC" — which contains WA. Then we need to continue processing.

Better: use a while loop: if stack ends with "W" and char == 'A': pop 'W', then continue checking again (with the new char being... hmm). Let's think: instead handle differently — when char == 'A' and stack top is 'W', pop the W, then push 'A', then check again whether new top is 'W'... Actually replacing W with AC: "...W A..." → "...AC A..." wait no, it replaces "WA" with "AC", so stack had ... W, and now A arrives → result ... A C. Then check if stack now ends with W (before the A we pushed) → i.e., if the char before was W, then we have "W A C" where the WA at position is leftmost. So we should pop that W too and replace → "A C C"? Let's check "WWA" expected "ACC". Stack method with while:

stack = []
for c in S:
  if c == 'A':
    while stack and stack[-1]=='W': stack.pop()  -- hmm but each pop corresponds to a replacement producing 'A','C'.

Better: process and count: let's do: if c=='A', k=0; while stack and stack[-1]=='W': stack.pop(); k+=1. Then push 'C'*k? Let's see: "WWA": stack=['W','W'], c='A': pop two W's, k=2, then push... result should be "ACC". Hmm, we popped 2 W's, produce "AC" then "C"? Let's think: W W A → leftmost WA at index1: W [WA] → W AC → WAC → leftmost WA at index 0 → AC AC = "ACC". So number of W's popped = 2, result contributes "A" + "C"*2? That's "ACC" - yes, one A then two C's? Wait: each replacement of WA gives AC. Two W's consumed... In WWA, only one W is consumed by the replacement? Let's trace: WWA → WAC (consumed second W and the A). Then WAC → ACC (consumed first W and the A... no). Hmm, WAC → replace WA (positions 0,1) with AC → ACC. So total consumed: 2 W's and 1 A, produced AC AC = A C A C? No wait: first replacement: W + AC = "WAC" (3 chars). Second: AC + C = "ACC". Hmm, the second replacement consumed W and A giving AC, plus the trailing C stays: "ACC". So yes, k W's popped produce A followed by k C's? For k=2: A C C — yes since after all the W's are consumed, we output "A" then "C"*k. Let's verify with "WWWWA": WWWW + A → result: each WA replaced... "WWWWA" → "WWACC"? Let's trace: leftmost WA at index 3: WWWW→WWW AC = "WWWAC" → leftmost at index2: "WW" + AC + AC = "WWACAC" → leftmost index1: "W" + ACACAC = "WACACAC" → "ACACACAC". So result is A followed by 4 C's = "ACACCC"? No: "ACACACAC" = A C A C A C A C, 8 chars. That's not "A" + "C"*4.

Hmm, so my simple stack model is wrong because the replacement creates new W-A adjacency? Let's re-examine. The stack approach: standard technique is push chars; when 'A' arrives and top is 'W', pop and push "AC" — but that leaves "AC" on top ending in 'C', fine. But the issue is the resulting "A" could combine with a preceding W. Let's reconsider "WWA" with the straightforward approach: stack=['W','W'], c='A': top is W → pop, push 'A','C' → stack = ['W','A','C']. Now the WA at index 0 is leftmost occurrence, so per rules it should be replaced: giving ['A','C','C'] = "ACC". Correct. So we need a loop: after pushing A, check if new top is 'W'... Let's write:

for c in S:
  if c == 'A':
    while stack and stack[-1] == 'W':
      stack.pop()
      # push 'A','C'
      stack.append('A')
      stack.append('C')
      # now the top is 'C', loop ends since top != 'W'
  else:
    stack.append(c)

Wait that while loop: after popping W and pushing A,C, top is 'C', so loop exits immediately. That doesn't chain. The chaining happens because the new 'A' we pushed... no, we pushed 'A' then 'C', so 'A' isn't on top. Hmm, in "WWA" case: stack ['W','W'], A arrives, pop W → ['W'], push A → ['W','A'] — but wait the A we pushed is part of the replacement, and it forms WA with preceding W. The rule says replace leftmost occurrence. Hmm, but with a stack we need to think about what's correct.

Let me think differently: the standard approach for this problem (AtCoder ABC 216? Actually it's ABC 216 ... hmm) Known problem: "WA" → "AC". Let me recall: it's AtCoder ABC 208? Let me just reason about the final result directly.

Claim: the final result: consider the string; think of processing. Actually a cleaner way: think of the process as: repeatedly scanning. Known solution: iterate through string maintaining a counter of consecutive W's? Let's think about what the final answer looks like.

Consider a maximal block structure. Let's think about what happens with "WWWWA": result "ACACACAC" (A C repeated 4 times). Hmm interesting. And "WWA" → "ACC"? That's not "ACAC"... Let me re-trace WWA.

WWA: occurrences of WA: index 1-2 (0-based: chars W(0) W(1) A(2)): "WA" at index 1. Replace with AC: W + AC = "WAC". Now "WAC" contains WA at index 0. Replace: AC + C = "ACC". Result "ACC". Length 3.

WWWWA: length 5. Trace: W W W W A → leftmost WA at index 3 → W W W A C (length 5) → leftmost WA at index 2 → W W A C A C → leftmost at index1 → W A C A C A C → leftmost at index0 → A C A C A C A C. Length 8.

Hmm, so WWA gives ACC (length 3) and WWWW A gives ACACACAC (length 8)? That's inconsistent... Let me re-trace WWA more carefully.

WWA: replace WA at index1 with AC: result is "W" + "AC" = "WAC". Now in "WAC", occurrences of WA: index 0 ("WA"). Replace: "AC" + "C" = "ACC". Yes, "ACC".

WWWWA: Let's do carefully. s = "WWWWA". Leftmost WA: positions 3,4. Replace: s = "WWW" + "AC" = "WWWAC". Leftmost WA in "WWWAC": positions 2,3. Replace: "WW" + "AC" + "C" = "WWACC". Leftmost WA in "WWACC": positions 1,2. Replace: "W" + "AC" + "CC" = "WACCC". Leftmost WA: positions 0,1: replace: "AC" + "CC" = "ACCCC".

I made an error before. So WWWW A → "AC" + "C"*3 = "ACCCC". Length 5. Good, consistent with WWA → "A" + "C"*1 = "ACC"? Wait WWA has 2 W's and gave "ACC" = A + CC, length 3. Hmm, k W's: WWA has 2 W's → A + CC (2 C's). WWWW A has 4 W's → A + CCCC (4 C's)? But my trace gave A + CCC (3 C's) for 4 W's. Let me redo.

s = "WWWWA" (4 W's + A, length 5).
Step 1: WA at index 3-4 → replace with AC: prefix "WWW" (indices 0,1,2) + "AC" = "WWWAC" (length 5).
Step 2: "WWWAC": WA occurrences: index 2 (W at 2, A at 3). Also index 1? char1='W', char2='W' → no. So leftmost at index 2. Replace: "WW" + "AC" + "C" (last char C) = "WWACC" (length 5).
Step 3: "WWACC": WA at index 1 (W at 1, A at 2). Replace: "W" + "AC" + "CC" = "WACCC".
Step 4: "WACCC": WA at index 0. Replace: "AC" + "CC" = "ACCCC" (length 5).

So 4 W's + A → "ACCCC" = A + 4 C's. Great, length 5 preserved. And WWA (2 W's + A) → A + 2 C's = "ACC". Consistent. Good, my earlier trace was wrong.

So the pattern: a run of W's followed by A produces A followed by (number of W's) C's, then the A is consumed. Then what if after that there's more? E.g., "WWAWA": W W A W A. Step 1: leftmost WA at index 1 → "WAC" + "WA" = "WACWA" → step: leftmost WA at index 0 → "AC" + "WA" = "ACWA" → leftmost WA at index 2 → "AC" + "AC" = "ACAC". So "WWAWA" → "ACAC".

Hmm. So with stack approach: does the naive stack work? Let's test naive stack (push each char; if char=='A' and top=='W': pop, push 'A','C' once) on "WWAWA":
- W → ['W']
- W → ['W','W']
- A: top W → pop → ['W'], push A,C → ['W','A','C']. Now top is C, but 'A' at index 1 with W at index 0 forms WA — leftmost occurrence is that one, so should be replaced. The naive stack stops. Wrong.

So need to handle: after pushing 'A', check the new top. Let's write a loop that handles cascading:

stack = []
i = 0
for c in S:
    if c == 'A':
        # repeatedly: while top is W, replace
        # but careful about order/positions
        ...

Alternative approach: think of the process differently. Let's think about the structure of the final answer.

Observation: The transformation "WA" → "AC" moves W leftward? Actually W A → A C: the A moves left past W. Hmm, the A moves left across the W, and W becomes C.

Alternative: think of processing from right to left? Let's think: the final answer. Let's think about a stack-based simulation that is correct.

Let me think about what "the leftmost occurrence" order implies. Consider processing the string left to right with a stack where we maintain an invariant that the stack contains no "WA". When we push a new character c:
- If c == 'A' and stack top == 'W': then we have a "WA" occurrence at the end of the stack. But is this the leftmost occurrence in the whole current string? The stack is supposed to be "WA"-free, and previous characters combined with c only can create new occurrences ending at c. Since c='A', only "WA" pattern, involving top char 'W'. Since stack (prefix) is WA-free, the only occurrence is the one ending at c — and it's the leftmost. So we must replace: pop 'W', push 'A','C'. Then the stack becomes ... + "AC". Now is the stack WA-free? Popping the 'W' removes it; the preceding char X (before the popped W) followed by 'A' could form "WA" if X=='W'. Then the occurrence is at an earlier position — is it leftmost? It's the only occurrence in the stack now (stack before was WA-free except the popped W... hmm, after popping the W, could there be other W followed by A? The stack was WA-free before; removing one char can only destroy occurrences, not create. So the stack minus popped W is WA-free, then we append 'A': only new possible occurrence is X+'A' where X = new top. So check again: if top == 'W', pop it and push 'A','C', repeat.

So the cascade: pop k W's, then result: for each popped W we push 'A','C'... Let's simulate: stack ends with ... X, W, W, A arriving? Let's do "WWA" with cascade: stack = ['W','W'] (WA-free ✓). c='A': top is W → pop → ['W'], push A,C → ['W','A','C']. Top is C, not W. Loop ends. Result "WAC" — but that contains WA! The problem: after pushing 'A' we pushed 'C' too, so the top is C, and the check "if top=='W'" fails. The cascade should be based on: after replacing, the new 'A' we pushed is adjacent to preceding W.

Hmm right. So the check must be: before pushing 'A', check if the char before the popped W is 'W'. Let's restructure:

count = 0
while stack and stack[-1]=='W':
    stack.pop()
    count += 1
# now count W's popped
if count > 0:
    # push 'A' then 'C'*count? But we showed WWWW+A → A + CCCC, i.e., A followed by count C's.
    stack.append('A')
    stack.extend('C'*count)

Wait check "WWA": count=2 → push A, CC → "ACC" ✓. "WWWWA": count=4 → "AC" + "CCC"? No: A + CCCC = "ACCCC" ✓ (length 5). Good.

Now what about "WWAWA"? Stack: ['W','W'] (after two W's). c='A': count=2, pop both → stack=[], count=2 → push A, CC → stack = ['A','C','C'] = "ACC". Then c='W': stack = ['A','C','C','W']. c='A': top is 'W', count=1 → pop → ['A','C','C'], push A, C → "ACCAC". Expected "ACAC"? Earlier I traced "WWAWA" → "ACAC". Let me re-trace.

"WWAWA" (5 chars: W W A W A).
Step 1: occurrences of "WA": index 1-2 ("WA"), index 3-4 ("WA"). Leftmost index 1. Replace: W + AC + WA = "WACWA" (length 5).
Step 2: "WACWA": WA at index 3-4. Also index 0? "WA" at 0-1: chars W,A → yes! "WACWA" — index0='W', index1='A' → "WA". Leftmost is index 0. Replace: AC + C + WA = "ACCWA"? Hmm: "WACWA" replace index0-1 with AC: "AC" + "CWA" = "ACCWA". Hmm wait the string "WACWA" = W,A,C,W,A. Replacing indices 0-1 (W,A) with AC gives A,C,C,W,A = "ACCWA". Then WA at indices 3-4 → replace: A,C,C,A,C = "ACCAC".

Hmm, so "WWAWA" → "ACCAC". My earlier trace was wrong (I mis-traced). Let's verify with the stack algorithm: gave "ACCAC" ✓.

Let me double check the stack algorithm correctness more rigorously. The claim: processing left to right, maintaining stack with no "WA", and when pushing 'A' with k trailing W's, result is popping k W's and pushing 'A' + 'C'*k.

But careful: what if after pushing 'A' + C's, and later more characters come, could an occurrence form earlier in the stack that isn't handled? The invariant: stack is always WA-free after processing. And when adding a new char c, the only new occurrences must end at position of c (since stack is WA-free, any occurrence not involving the new char doesn't exist). Occurrences ending at c: "WA" with c='A' and previous char 'W' (only one, but cascade through popped W's). Also could there be occurrences involving c in a middle position? c='A' can't be the 'W'. So fine.

Now the cascade: after popping the k W's, we push 'A' followed by k C's. But wait — the invariant "stack WA-free": popping k W's and pushing "A" + "C"*k — check the boundary: the char before the popped W's is X (or nothing). If X == 'W', then X followed by 'A' forms "WA"! That violates the invariant. Hmm.

Hmm, so consider "WWWAWA"? Let's compute: stack ['W','W','W'], c='A': pop 3 W's, push A, CCC → "ACCC". Check: X is nothing (stack empty). Fine. But consider "AWWA": stack ['A','W','W'], c='A': pop 2 W's → ['A'], push A,CC → ['A','A','C','C'] = "AACC". The boundary: X='A', then 'A' — no WA. Fine.

Consider "WWWA" where stack has W before... Actually the popped W's are all W's, and before them could be more W's? No — we pop all trailing W's in the cascade, so the char before them isn't 'W' (by definition of trailing run). Wait, but if stack was ['W','W','W'] and we pop all trailing W's → 3 popped, so before them nothing. In general, we pop the maximal trailing run of W's, so the char before them is not 'W'. Good. So invariant preserved: stack WA-free after push? We need also to check no "WA" formed inside "A"+"C"*k — no. And the boundary char X (not 'W') followed by 'A' — no WA. ✓.

So algorithm: 
stack = []
for c in S:
    if c == 'A':
        k = 0
        while stack and stack[-1] == 'W':
            stack.pop(); k += 1
        if k:
            stack.append('A')
            stack.append('C'*k)  # careful
    else:
        stack.append(c)

Wait but hold on: is this correct in general? Let's verify with a tricky example: "WAWA" — stack: ['W'], c='A': pop 1 W, push A, C → ['A','C'] = "AC". Then c='W': ['A','C','W']. c='A': pop 1 W → ['A','C'], push A,C → ['A','C','A','C'] = "ACAC".

Direct trace: "WAWA": leftmost WA at index 0 → AC + WA = "ACWA" → leftmost WA at index 2 → AC + AC = "ACAC" ✓.

Another: "WWAA": stack ['W','W'], c='A': pop2, push A,CC → "ACC". c='A': stack top 'C' → push A → "ACCA". Direct: "WWAA": WA at index1 → "WAC" + "A" = "WACA" → WA at index 0 → "ACC" + "A" = "ACCA" ✓.

Now efficiency: each char processed once, the while loop total pops bounded by total pushes. Fine.

Let me also handle potential edge: what about characters other than W and A, e.g., "WAX"? push as normal.

Hmm, but wait. Is the leftmost-first rule equivalent to this stack approach? Let's think about whether the final result is order-independent (confluent). The stack approach implicitly assumes something. Let's verify with a potentially problematic case: "WA WA" ... Let's test with brute force mentally on a few more:

"AWA": stack ['A'], c='W' → ['A','W'], c='A': pop 1 → ['A'], push A,C → ['A','A','C'] = "AAC". Direct: "AWA": WA at index 1 → "A" + "AC" = "AAC" ✓.

"WWA" done. "WWWAA": stack: W,W,W then A: pop 3, push A,CCC → "ACCC", then A → "ACCCA". Direct: "WWWAA": WA at index 2 → "WW" + "AC" + "A" = "WWACA" → WA at index1 → "W"+"AC"+"CA" = "WACCA" → WA at index0 → "AC"+"CCA" = "ACCCA" ✓.

Good.

Now implement efficiently. Using a list and join. For large input 3e5, fine.

Actually simpler: we can build output as list of strings.

Code:

import sys
def main():
    s = sys.stdin.readline().strip()
    res = []
    for c in s:
        if c == 'A':
            k = 0
            while res and res[-1] == 'W':
                res.pop()
                k += 1
            if k:
                res.append('A')
                res.append('C' * k)
        else:
            res.append(c)
    print(''.join(res))

Hmm, but 'C'*k could be large; fine.

Wait, but there's a subtlety: what about the case where c == 'A' but the trailing W's... after pushing 'A' + k C's, then a subsequent 'A' arrives: top is 'C' → just push 'A'. Correct.

Hmm, but is there a case where the answer differs from the "leftmost" order because of a WA occurrence formed later within the already-processed prefix? No, since prefix is maintained WA-free.

But one more subtlety: is it valid to say the leftmost occurrence rule forces this cascade? In "WWA", after first replacement we get "WAC", and the remaining occurrence at index 0 must be replaced. Our stack handles it by counting. But does the order of processing matter for the final result? Since our stack is derived assuming a specific order that matches "leftmost", and it's consistent, I trust it. But let me double-check with a brute-force reasoning on a slightly complex example: "WWAWWA"?

Stack: W,W → ['W','W']; A: pop 2, push A,CC → ['A','C','C']; W → [...,'W']; W → [...,'W','W']; A: pop 2 → ['A','C','C'], push A,CC → ['A','C','C','A','C','C'] = "ACCACC".

Direct: "WWAWWA" (W W A W W A):
Step1: leftmost WA at index 1 → W + AC + WWA = "WACWWA".
Step2: "WACWWA": WA occurrences: index0 (W,A) yes; index 4 (W,A) yes. Leftmost 0 → AC + CWWA = "ACCWWA".
Step3: "ACCWWA": WA at index 4 → "ACC" + "W" + "AC" = "ACCWAC"? Let's index: A C C W W A: WA at indices 4,5 → replace: "ACCW" + "AC" = "ACCWAC".
Step4: "ACCWAC": WA at index 3 → "ACC" + "AC" + "C" = "ACCACC" ✓. Great matches.

Good. Let me write the final code.

Reading input: use sys.stdin.read().strip() to handle possible newline/whitespace.

Final code.
</thinking>

## Approach

Process the string left‑to‑right with a stack (list) that always contains **no** `"WA"` substring.

When a new character arrives:
- If it's not `'A'`, just push it (it can't create a `WA` ending at itself... well, actually `'W'` can't form `WA` alone since we need `A` as the second char).
- If it's `'A'`, a new occurrence of `WA` can only end at this position. So while the top of the stack is `'W'`, that occurrence is the leftmost one, and replacing it pops the `W` and contributes an `A` followed by a `C`.

Tracing carefully (e.g. `WWWWA → WWWAC → WWACC → WACCC → ACCCC`), popping `k` trailing `W`'s and then the arriving `A` yields `A` followed by `k` `C`'s. Since we pop the maximal trailing run of `W`, the character before them is not `W`, so the stack stays `WA`-free (invariant maintained), and no other occurrence can exist.

Each character is pushed once and popped at most once, so it's O(n).

Verification on samples:
- `WACWA`: push W; A pops W → `AC`; push C; push W; A pops W → `ACAC` ⇒ `ACCAC` ✓
- `WWA`: two W's, then A pops 2 → `A` + `CC` = `ACC` ✓
- `WWWWW`: no `A` ⇒ `WWWWW` ✓

```python
import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        print("")
        return
    s = data[0]
    res = []
    append = res.append
    for c in s:
        if c == 'A':
            k = 0
            while res and res[-1] == 'W':
                res.pop()
                k += 1
            if k:
                append('A')
                append('C' * k)
        else:
            append(c)
    sys.stdout.write(''.join(res) + "\n")

main()
```