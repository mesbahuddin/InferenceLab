<thinking>
Simple stack approach: iterate, maintain output list; when we append 'A' and previous char is 'W', pop the 'W' and append 'AC'.

Let's do: out = []; for c in S: if c=='A' and out and out[-1]=='W': out.pop(); out.append('A'); out.append('C') else out.append(c).

Wait, careful: after popping W and appending "AC", could new WA form? "AC" — no W. But popping W might expose a preceding 'W' followed by... the 'A' we just added, so "W" + "A" -> need to check again. Actually standard: process with stack, when we see 'A' and top is 'W', we push 'A','C' after popping W. Then the next character... Let's verify with WWA: out empty, 'W' -> [W]. 'W' -> [W,W]. 'A': top is W, pop -> [W], append A, C -> [W,A,C]. Result "WAC" — contains WA. Hmm, so we need repeated. Let's handle: use loop — while last two are 'W','A', replace. Actually better: after appending, check the end repeatedly.

Alternative: process differently: instead build output, when we see 'A' and top is 'W', pop W, then append 'A','C'. But then if new top is 'W'... that 'W' followed by 'A' forms WA. So we should then again check. Use while loop: while out and out[-1]=='W' and ... hmm but the character after the popped W is 'A' we're appending.

Let's think: we append 'C' after 'A'. The 'A' is followed by 'C', not part of WA. But the 'A' preceded by whatever was before the popped W. If that is 'W', we get "WAC" pattern needing another op. But note "WAAC"? Wait original: W W A — the string "WWA". After first op -> "WAC" -> then "ACC".

So the while loop: after popping W and appending 'A','C', check if out[-2]... hmm we'd need: while out and out[-1]=='A' and (need previous to be W). Actually we can handle: while len(out)>=2 and out[-2]=='W' and out[-1]=='A': pop, append A,C. But after appending A, C, out[-1] is 'C', so that check fails.

Better approach: think of it as: we process and consider state — instead push 'A' then check with new top. Let's do:

out = []
for c in s:
    out.append(c)
    while len(out)>=2 and out[-2]=='W' and out[-1]=='A':
        out[-2]='A'; out[-1]='C'
        # now check again? out[-1]='C', out[-2]='A', no WA at end. But could WA form earlier? The 'A' at position -2 preceded by W: e.g. "WWA" -> after processing: out = W,W,A -> becomes W,A,C. Now out[-2]='A' preceded by 'W' at index 0: "WAC" — WA at index 0,1. So we need to continue.

Hmm, so let's just do the loop differently: maintain a check on the last two chars where the last two chars could be 'W','A' only if the last char appended is 'A' and the one before... but after replacement the last char is 'C'. So the WA forms at positions len-3, len-2 (W at len-3, A at len-2, C at len-1).

Alternative cleaner: use stack of chars where we push 'A' and handle: when top of stack is 'W' and we push 'A', we replace: pop 'W', push 'A','C'. Then check again if new top is 'W'... but new top would be... wait after popping W, top is the char before. If it's 'W', then we have "W" then we push 'A' — but that A is now the current char. Hmm.

Let me restructure: For each char c:
- if c == 'A':
   while out and out[-1] == 'W': out.pop() ... no, that's wrong because the W's popped only pair with this A once, then the result... Let's think again with WWA: out=[W,W], c='A'. Pop W -> [W], now top is W again. Continue? If we pop again -> [], push A,C -> "AC". Correct answer! But is that right in general? Consider "WWAA"? Let's simulate: string WWAA. Leftmost WA at index 1-2 -> "WAC A"? Replace positions 2,3: "W" + "AC" + "A" = "WACA". Then WA at 0-1 -> "ACCA". So answer ACCA.

With my "pop all W then push AC" approach: out=[W,W], first A: pop both -> push A,C -> [A,C]. Second A: top is 'C', so push -> [A,C,A]. Result "ACA" — wrong (should be ACCA).

So the correct approach: only pop one W, and then continue handling.

Standard solution: process from left, use a stack; when top is 'W' and current is 'A', pop and push 'A','C'... then result for WWAA: out=[W,W], c=A: pop W -> [W], push A,C -> [W,A,C]. Next c=A: top is 'C', push -> [W,A,C,A] = "WACA". That's the state after first op. But then we still need "ACCA". So we need to continue the replacement: at the end we have WA at positions 0-1.

Hmm, so a single left-to-right pass with stack doesn't directly work because the leftmost replacement creates new opportunities to the left... Actually wait. Let's reconsider: leftmost-first order. In WWA, leftmost WA is at index 1-2. Replace -> WAC. Then leftmost WA at 0-1 -> ACC. So the result ACC.

Stack approach: think of it as when we see 'A' and previous char is 'W', we produce "AC". But the newly created 'A' can combine with a preceding 'W'. So: when we process character c:

Let out be the current result list (which is guaranteed WA-free? No, that's the issue).

Hmm, alternative: Let's think about the final answer. Let's think of the transformation recursively. Consider processing string and think of it as: the final string has no "WA". Let's think about what happens.

Actually simpler approach: just repeatedly do replacement with efficient search. Number of operations could be O(n) total? Each operation replaces WA with AC. Total operations — is it bounded? Consider "WWWW...WA" with k W's: that takes k operations. Each operation reduces... hmm, total operations could be O(n^2)? Let's think: string of k W's followed by A. Operation 1: leftmost WA is the last W and A -> becomes ...W ACC. Now we have (k-1) W's followed by "ACC". Then the leftmost WA is the last of remaining W's followed by A (the A in AC). Replace -> ACC ACC... So k operations. Total work if done naively O(n) per op -> O(n^2) = 9e10, too slow.

Better: use stack approach carefully.

Let's think about the process with stack. Claim: process characters left to right, maintaining stack that represents the current string, but the string may contain "WA" only at the boundary involving the last 'A' added... Hmm.

Let's think: define the operation as processing 'A'. When 'A' arrives, the current stack's tail might end with W's. Actually here's a thought: Let's think of the final answer computed by a stack where we push chars, and when we push 'A' and top is 'W', we pop W and push 'A','C', then we again check whether the top is 'W' — wait after pushing A, the top is A, then C. Hmm.

Let's re-think using the actual leftmost order. The key: the string can be processed such that the answer is: repeatedly, replace WA -> AC. Let's characterize: think of a run of W's followed by A: W^k A -> ? For k=1: WA -> AC. k=2: WWA -> WAC -> ACC. k=3: WWWA -> WWAC -> WACC -> ACCC. So W^k A -> A C^k. Interesting.

Now what about more complex cases, e.g., "WAWA"? Leftmost WA at 0-1 -> ACWA, then WA at 2-3 -> ACCAC. Stack approach: out=[], W -> [W]; A: top W -> pop, push A,C -> [A,C]; W -> [A,C,W]; A: top W -> pop, push A,C -> [A,C,A,C]. Result ACCAC ✓.

"WACA": out=[W]; A: pop -> push A,C -> [A,C]; C -> [A,C,C]; A: top C -> push -> [A,C,C,A] = "ACCA". Check: WACA -> leftmost WA at 0-1 -> "ACCA" ✓ done.

Now "WWAA": out=[W]; W -> [W,W]; A: top W -> pop -> [W], push A,C -> [W,A,C]; A: top C -> push -> [W,A,C,A] = "WACA". Hmm but the correct result is ACCA. So the stack needs further processing at the end: "WACA" still has WA at the beginning.

So the stack state after processing may have a trailing unresolved WA. Specifically, in "WACA", the W at position 0 followed by A at position 1. The issue: after we pop a W and push "AC", the A we push is immediately followed by C, so no WA involving it. But the popped W's predecessor might be a W, forming W + A -> WA.

So the fix: when we pop a W because of the incoming A, and the new top is W, we pop again... but only for one A? Let's re-examine WWA: out=[W,W], A arrives: pop W -> [W]. Now the A is the current char. The new top is W, followed by A (current) -> that's a WA occurrence. So we should pop again -> [], push A,C -> [A,C] = "AC" ✓.

WWAA: out=[W,W], first A: pop W -> [W], top is W again, pop -> [], push A,C -> [A,C] = "AC". Second A: top is C, push -> [A,C,A] = "ACA". But correct answer is "ACCA". ✗.

Hmm. So that's wrong. The issue: after "AC" (from WWA), the string is "ACA" but correct final is "ACCA". Let's re-derive: WWAA.

WWAA: leftmost WA is at index 1-2 (0-based: chars W(0),W(1),A(2),A(3)). WA at index 1-2. Replace with AC: W(0) A C A(3) -> "WACA". Now leftmost WA at 0-1: replace: A C C A -> "ACCA". So answer ACCA.

So indeed the second A does not merge with the first A's result... In my "pop all W" approach I got ACA which is wrong.

Let's think more carefully. Let's simulate a stack algorithm properly: We maintain a stack representing the current string after performing all possible operations that affect only the prefix processed so far? The problem is that operations near the left boundary can be delayed.

Hmm, let's think about which operations are "resolved". Let's define: process left to right. When we add character at position i, the previous characters may contain unresolved "WA" occurrences? Let's check: after processing "WWA" we got... the state after processing prefix "WWA" fully reduced is "ACC". After processing "WWAA" fully: "ACCA". Note that "ACC" is a prefix of "ACCA". Good. After processing "WAC": fully reduced "ACC". After "WACA": "ACCA". So the fully-reduced prefix is a prefix of the fully-reduced longer prefix? Let's check "WWA" -> "ACC"; "WWAC" -> W W A C -> leftmost WA at 1-2 -> W A C C -> leftmost WA at 0-1 -> A C C C. So "WWAC" -> "ACCC". Prefix "WWA" -> "ACC", which is a prefix ✓.

Is it always true that the reduced prefix is a prefix of the reduced full string? Since operations are applied to leftmost occurrence, and the order of operations... Hmm, an operation on the prefix could be blocked/delayed only by characters to the right? Operations only depend on local context. Since we always apply the leftmost, the reductions in the prefix region happen in order. Actually there's a subtlety: whether a "WA" at the boundary of prefix is applied depends on whether the A is followed by... no, WA replacement only depends on the two chars. So the whole process is confluent-ish. I think the reduced string of a prefix is a prefix of the reduced string of the whole (as long as the process terminates and result is unique — Church-Rosson? The rewriting rule WA -> AC. Is it confluent? Consider overlapping rules: "WA" appears; can two occurrences overlap? WA and WA overlapping would need sharing a char: positions i,i+1 and i+1,i+2 — needs S[i+1]=='A' and S[i+1]=='W', impossible. So no overlaps; the rewrite system is non-overlapping hence confluent, so the normal form is unique.)

Given confluence, the normal form of a prefix is a prefix of the normal form of the whole string? Hmm, normal form of prefix P: since rewriting is local and non-overlapping, and normal forms are unique. If P reduces to N, then P + rest reduces to N + rest'. Actually rewriting: if P ->* N then P+R ->* N+R' where... hmm not exactly since replacements in R portion don't interact with N. Since rules don't cross the boundary unless... a rule WA could cross the boundary between P and R. In that case, in the full reduction, the crossing occurrence would be handled. But the leftmost strategy: any occurrence crossing the boundary involves the last char of P being 'W' and first char of R being 'A'. If P's normal form N ends with 'W' and R starts with 'A', then the crossing occurrence exists.

So: N (normal form of S) — I claim N = N_P + (reduction of the rest given boundary). This is getting complicated. Let's just design an algorithm directly.

Alternative approach: think in terms of a stack where we handle "WA -> AC" as: maintain a stack. For each char c:
- if c == 'A' and stack non-empty and stack top == 'W': we pop the W and push "AC"... but the created A might interact with the element below.

Key insight: Let's think about the structure. Since the rewriting is non-overlapping and confluent, we can compute the normal form using a stack: process characters; push each char; whenever the top two are 'W','A' — but with leftmost strategy, the order might matter? Since confluent, order doesn't matter for the final result! Great. So we can use any strategy, e.g., repeatedly reduce any occurrence until none. So use a stack: push chars, and after pushing, while top two form "WA", replace. But after replacement the top is 'C', so the while loop exits immediately. However, the new 'A' we created could form "WA" with the element below it (which would be at position -2 after pushing C). Wait: stack = [..., W, A] -> replace top two -> [..., A, C]. Now the 'A' is at position -2. If the element at position -3 is 'W', then we have W,A,C — contains WA at positions -3,-2. So we need to check further back.

So the rule: after pushing and reducing, check if stack[-3]=='W' and stack[-2]=='A' and stack[-1]=='C'. Then we reduce positions -3,-2: -> stack becomes [..., A, C, C]. Then check again stack[-4]=='W' and stack[-3]=='A'... Hmm.

So essentially: maintain the invariant that stack contains no "WA". When we push char c:
- push c.
- then: if the last two are 'W','A' -> replace with 'A','C'. Now the tail is A,C. Check if the char before the A is 'W': if so, that char W and the A form WA. But reducing them gives A,C, and the tail becomes A,C,C and we check one more back, etc.

So algorithm: keep a count. Let's define the stack as a list. When we push 'A' after some W's: Actually let's handle it simply:

Let me define: stack holds the current reduced string (no WA inside). For each new char c:
  if c == 'A' and stack and stack[-1] == 'W': pop the W, then we need to output 'A','C' but first check whether new top is 'W': 
  Hmm, let's just implement the loop:

  stack.append(c)
  while True:
      if len(stack)>=2 and stack[-2]=='W' and stack[-1]=='A':
          stack[-2]='A'; stack[-1]='C'
          continue  # tail is now A,C; can top two be WA? No. So this branch never repeats directly.
      elif len(stack)>=3 and stack[-3]=='W' and stack[-2]=='A' and stack[-1]=='C':
          # reduce positions -3,-2
          stack[-3]='A'; stack[-2]='C'
          continue
      else:
          break

Hmm, but after the first reduction, stack[-1]='C', and stack[-2]='A', stack[-3] might be 'W'. Then we reduce -3,-2 -> stack[-3]='A', stack[-2]='C'. Now tail: A,C,C. Then check stack[-4]=='W'? and stack[-3]=='A'? Yes possibly. So loop continues: condition len>=4 and stack[-4]=='W' and stack[-3]=='A' and stack[-4]... this becomes a pattern: check if the char before the "AC..." block... Hmm, let me restate.

After a chain of reductions, the tail looks like: [X, A, C, C, C, ...] where X could be 'W'. Actually let's think about it more cleanly.

Alternative clean approach: think of the stack as (base string, and a "pending" structure). Let's think of the structure of the result: the normal form never contains "WA". Let me think about representing the stack as: a list of characters, plus handling.

Simplest robust approach: use the observation that the process is equivalent to: result = ? Let's think recursively with a stack where we store pairs.

Actually, let's just implement with a counter. Observation: when we push 'A' onto a stack ending with W's: Suppose stack = T + W^k (k >= 1), and we push 'A'. Then the rightmost WA is at the last W and A. Reduce: T + W^{k-1} + A + C. If k-1 >= 1, then T + W^{k-1} ends with W and followed by A: another WA. So repeat: eventually all k W's consumed: T + A + C^k? Wait but careful: each reduction: the WA formed by the last remaining W and the A... Let's do k=2: T + W W A. Leftmost? Any occurrence. Reduce the rightmost: T + W (AC) = T + W A C. Then WA at W,A -> T + A C C. So result T + A + C^k where k=2. For k=1: T + W A -> T + A C = T + A + C^1. So yes: pushing 'A' onto stack ending with k W's (k>=1) gives T + A + C^k.

But wait — this must be consistent with the correct answer, including T. And T itself is reduced (no WA). But is T + A + C^k fully reduced? T has no WA, and T ends with a char that's not 'W' (since all W's were popped... unless T is empty or T ends with non-W). Yes T doesn't end with 'W' by construction. So T + A + C^k contains no WA. 

But hold on — is this consistent with the leftmost strategy and the global answer? Since confluent, yes, any strategy gives the same normal form. Let's verify with WWAA using this: 
- push W: stack [W]. 
- push W: [W,W]. 
- push A: stack ends with 2 W's, so pop 2 W's, push A, C, C: [A,C,C]. Hmm, that gives "ACC" for prefix "WWA"... wait prefix "WWA" -> "ACC" ✓ (k=2 gives A C^2 = ACC ✓).
- push A: stack [A,C,C], top is C, so just push: [A,C,C,A] = "ACCA" ✓ correct!

Another check: "WACWA": 
- W: [W]
- A: pop W (k=1), push A,C: [A,C]
- C: [A,C,C]
- W: [A,C,C,W]
- A: pop W (k=1), push A,C: [A,C,C,A,C] = "ACCAC" ✓ matches sample 1.

"WWWWW": all pushed, no A: "WWWWW" ✓.

Great. So the algorithm: maintain stack (list). For each char:
- if c == 'A': k = count of trailing 'W's; pop k W's; append 'A' and 'C'*k.
- else: append c.

But popping k W's — we can do it efficiently by tracking, but total pops across the whole run are bounded by n overall? Each pop removes a W permanently; total pops ≤ n. So it's O(n) amortized. But careful with k computation: counting trailing W's each time might be O(n) per 'A' if there are many trailing W's... but we only pop them, so the count equals number popped, amortized O(n).

Implementation with list:
```python
import sys
def main():
    s = sys.stdin.readline().strip()
    out = []
    for c in s:
        if c == 'A':
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            out.append('A')
            out.extend('C'*k)  # or out.append('C'*k)
        else:
            out.append(c)
    print(''.join(out))
main()
```
Using out.append('C'*k) as a single string element works with join. Fine.

Actually we could use a string-based approach but list is fine. n=3e5, fine.

Alternatively simpler: since after reducing, out never ends with ... hmm, out can end with 'W'. Fine.

Let me also consider: could out end with 'A' followed by something creating WA? No, since 'A' then next char pushed... if next char is 'W', then we have "...A W", no WA. Then if next is 'A', we handle popping W's.

Edge: reading input — use sys.stdin.read().strip() maybe better in case of newline handling.

Let me write final code.

I'll use a list of chars and join.

Double-check the confluence argument for correctness once more with a tricky example: "AWA". 
- 'A': out empty (no trailing W), push A: [A].
- 'W': [A,W].
- 'A': pop W (k=1), push A,C: [A,A,C] = "AAC". Simulate: "AWA" -> leftmost WA at 1-2 -> "A" + "AC" = "AAC" ✓.

"WAWA": W -> [W]; A -> pop, push A,C -> [A,C]; W -> [A,C,W]; A -> pop W, push A,C -> [A,C,A,C] = "ACCAC". Simulate: WAWA -> ACWA -> ACCAC ✓.

"WAWWA": [W]; A->[A,C]; W->[A,C,W]; W->[A,C,W,W]; A-> pop 2 W's, push A, CC -> [A,C,A,C,C] = "ACCACC". Simulate: WAWWA -> ACWWA -> ACWAC -> ACCACC ✓ (ACWWA: leftmost WA at index 2-3 -> "AC"+"AC"+A = ACACA? wait let's redo: "ACWWA" - occurrences of WA: index 2-3 (W,W? no). Let's index: A(0) C(1) W(2) W(3) A(4). WA occurrences: (3,4) = W,A ✓. Also (2,3) = W,W ✗. So replace (3,4): A C W A C = "ACWAC". Then WA at (2,3): replace: A C A C C = "ACCACC" ✓.

Great.

Code:

```python
import sys

def main():
    s = sys.stdin.read().strip()
    out = []
    for c in s:
        if c == 'A':
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            out.append('A')
            if k:
                out.append('C' * k)
        else:
            out.append(c)
    sys.stdout.write(''.join(out) + '\n')

main()
```

That's it.
</thinking>

## Analysis

The rewrite rule `WA -> AC` never has overlapping occurrences (two occurrences would require a character to be both `A` and `W`), so the system is non-overlapping and confluent — the final normal form is unique, and we may reduce in any order we like.

This lets us use a stack, processing characters left to right and keeping the stack free of `WA`:

- If the character is not `A`, just push it.
- If the character is `A` and the stack ends with `k` (`k ≥ 1`) `W`s:
  - Reduce rightmost `WA` → `...W^(k-1) A C`. The new `A` again follows a `W` (if `k-1 ≥ 1`), so we repeat until all `W`s are consumed.
  - Result: push `A` followed by `C` repeated `k` times, i.e. `A C^k`.
- If `k = 0`, just push `A`.

The stack never ends in a state containing `WA`: everything before the reduced tail contains no `WA`, and it doesn't end with `W` (all were popped), so `... A C^k` is safe.

Total pops are bounded by `n`, so the algorithm is `O(n)`.

**Verification with samples:**
- `WACWA` → `[A,C]` → `[A,C,C]` → `[A,C,C,W]` → pop W, push A,C → `ACCAC` ✓
- `WWA` → `[W,W]` → pop 2 W's, push `A` + `CC` → `ACC` ✓
- `WWWWW` → `WWWWW` ✓

```python
import sys

def main():
    data = sys.stdin.read().strip()
    out = []
    for c in data:
        if c == 'A':
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            out.append('A')
            if k:
                out.append('C' * k)
        else:
            out.append(c)
    sys.stdout.write(''.join(out) + '\n')

main()
```