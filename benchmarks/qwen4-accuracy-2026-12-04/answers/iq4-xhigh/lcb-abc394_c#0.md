<thinking>
We need to process: replace "WA" with "AC" repeatedly, leftmost first.

Note: replacing "WA" with "AC" — the "A" at position... Let's think. Consider stack-based approach. Key observation: "A" followed by... Actually a known trick: process with a stack. When we see "WA", we output "AC". The result: any 'A' before a 'W'... hmm.

Let's think: the operation replaces WA with AC. Think of it as: the leftmost occurrence. Let's think about what happens with a stack.

Consider the string as built left to right. Hmm, but replacement creates a new "A" then "C". So "WAWA": leftmost occurrence is position 1-2 → "ACWA" → then WA at 3-4 → "ACAC". Simple.

Consider "WWA": W W A → leftmost WA is at 2-3 → W AC → then WA at 1-2 → AC AC = ACC.

Consider "WAWWA": positions: WA at 1-2, WA at 4-5. Leftmost first: AC W WA → "ACWAC"? Wait replace positions 4-5 with AC: "ACW" + "AC" = "ACWAC". Then WA at 3-4: "AC" + "AC" + "AC" = "ACACAC". Hmm.

Let's think with a stack. Push characters. When top two are 'W','A' i.e. we have stack ending with W then we push A: replace with A, C? Actually let's think: whenever we would have "...WA" at the end of the stack, that means the leftmost occurrence... hmm, not necessarily since leftmost is processed first, but the resulting string is the same regardless of order? Actually the problem says leftmost, but result may be confluent. Let's check: does it matter? Consider "WWA" → only choice. Consider a string with multiple non-overlapping occurrences — order doesn't matter since replacements are independent (each produces AC, doesn't create new W... wait it produces A and C. The A could combine with a following W to make AW? no that's not WA. Hmm, "WA" requires W followed by A. Creating "AC" where a W preceded: W + AC = WAC — that creates a new WA! So order matters potentially. But leftmost-first: taking leftmost first means... Hmm.

Let's think about the stack approach: build result stack; for each char c: if c == 'A' and stack nonempty and stack top == 'W': pop 'W', push 'A', push 'C'? Wait that's replacing WA with AC: stack becomes ...A C. Hmm but then next char might be W making "ACW", no new WA. Actually if the top is 'W' and we push 'A', we get 'W','A' → replace → 'A','C'. Then continue. But is this stack approach equivalent to leftmost-first processing? Let's think: the stack processes left to right, and the leftmost occurrence in the current string... Hmm.

Actually there's a known AtCoder problem (ABC 200 something? "WA" -> "AC"). I recall AtCoder ABC 158? Hmm. Let me think of the known solution: repeatedly replace. A common trick: note that "AA" stays, "AW" stays, and pattern: the answer is computed by scanning: the substring "WA" -> "AC" cascades.

Let's think about what final string looks like. The operation: WA → AC. Think of W as pushing and A... Let's define mapping: consider string of W's and A's only relevant. Consider "WWA" → "ACC". "WWWA" → W W WA → W WAC → W ACAC? wait careful: "WWW" + "AC"? Let's do: S = "WWWA". Leftmost WA at positions 3-4 → "WW" + "AC" = "WWAC". Then WA at 2-3 → "W" + "AC" + "AC" = "WACAC". Then WA at 1-2 → "ACACAC". So "W^n A" → "AC" repeated n times. 

So with stack: push W's; when we see A and top is W, pop W, output A, C. Then stack top after pushing A,C: 'C', so next char: if next is 'W'... e.g. "WWAA": stack: W,W then A: pop W push A C → stack W,A,C. Next A: top is C, so just push A → W,A,C,A. Then result "WACA"? But expected? Let's compute manually: "WWAA": leftmost WA at 2-3 → W + AC + A = "WACA". Then contains WA at 1-2 → AC + C + A = "ACCA". So expected "ACCA". My stack gave "WACA" — wrong because after popping W and pushing A,C, the new A at the top... wait stack is W, A, C — the W is still there, and the A we just created is at position after W. Hmm, but stack order: stack had [W, W], we pop top W (position 2), push A, C → [W, A, C]. But the WA occurrence is W(position1), W(position2)... no wait, WA occurrence uses position 2 and 3 (the A). After replacing, we get [W, A, C] where W at pos 1 followed by A — that's a new WA occurrence! So the stack approach must check again: after pushing A, top is... hmm we need to check whether the new A creates WA with the element below it.

Better: after pushing A and C: we push A, then check: stack now [..., W, A] → replace → [..., A, C]. Hmm, we should do it iteratively: push A; while stack length >=2 and stack[-2]=='W': pop the W, then we have stack[-1] = ... Actually let's restructure: process character A: we want to append A. Before appending, check if the top of stack is W: if so, pop W, then we need to place A and C but the A placed might merge with element below... Actually the A placed: after popping W, we append A. Then check if stack[-2] == 'W'? Then pop again... but careful: the C from previous replacement is below.

Let's think more carefully with a stack where each element is a char and we handle cascade:

```
stack = []
for c in s:
    if c == 'A':
        while stack and stack[-1] == 'W':
            stack.pop()
            # now stack top is either empty or something
            # we need to push A here... but it might merge
            # Actually the WA we just consumed: replace with AC
            # push A, then check if that A creates new WA with stack[-2]
            stack.append('A')
            stack.append('C')
            # hmm, but then the A at stack[-2]... 
```

Hmm. Let me reconsider. Let me think of it differently. Consider the string as sequence, and think about final result.

Alternative approach: simulate with a stack where we process and the invariant is that the stack contains no "WA" substring. When we push a new character c:
- If c == 'A': check if stack top is 'W'. If yes, pop W, and then we need to append 'A','C' — but appending 'A' might form "WA" with the new stack top? The new stack top after popping W: what can it be? If it's 'W', then yes we'd form WA again. But can stack top be 'W' after popping? The stack has no "WA" so a W can be followed by anything except A. The element below... hmm the popped W was the top, so the element now at top is stack[-1] which is whatever preceded the W. It could be 'W' (like "WW" in stack — that's allowed since WA means W followed by A). So yes, cascading.

So: c == 'A': 
- count k = number of consecutive W's at the top of the stack. Pop all of them. Then append 'A' followed by ... hmm, is it "AC" repeated k times? From the "W^n A" example: result is (AC)^n. And that's exactly: the W's are the top k of the stack, and result appends "AC" k times. Let's verify with a case: stack = "W W" (from "WW"), then A: k=2, append "ACAC" → "WWAA" processed gives "WACA"? Let's recompute manually: "WWAA" final answer we computed is "ACCA". Hmm, stack gives "ACAC" which is wrong!

Hmm wait, I mis-simulated. "WWAA": process W → stack [W]. Process W → stack [W,W]. Process A: top is W, so WA occurrence → replace → [W, A, C]. But then WA at positions 1-2 again. Hmm. So the result should be... Let me redo: "WWAA". Leftmost WA: position 2-3 (the second W and the first A). Replace with AC: "W" + "AC" + "A" = "WACA". Then leftmost WA in "WACA": position 1-2 → "AC" + "CA" = "ACCA". So answer ACCA.

Now stack approach: after replacing, stack = [W, A, C] which contains WA — invariant broken. So the correct handling: when we push A and stack top is W, we pop W and push A, and then the new A is at top with element below it possibly W. So we need a loop:

```
stack = []
for c in s:
    stack.append(c)
    while len(stack) >= 2 and stack[-2] == 'W' and stack[-1] == 'A':
        stack[-2] = 'A'
        stack[-1] = 'C'
        # now stack[-2] = 'A', stack[-1] = 'C', continue loop
```
Wait after replacing WA with AC at the top: stack[-2]='A', stack[-1]='C'. Then loop again checks stack[-2]=='W' — it's 'A' now, so loop ends. But we should check whether the new A at stack[-2] forms WA with stack[-3]. So after setting stack[-2]='A', we need to check stack[-3]=='W'. The loop condition checks positions -2 and -1, so we need to shift. Let's restructure:

```
for c in s:
    stack.append(c)
    while len(stack) >= 2 and stack[-2]=='W' and stack[-1]=='A':
        stack[-2] = 'A'
        stack[-1] = 'C'
        # now the A is at position -2; check with -3
        if len(stack) >= 3 and stack[-3]=='W':
            # the A at -2 followed by C at -1 doesn't form WA with -3 since A is at -2 and -1 is C
            # WA needs W then A adjacent. stack[-3]='W', stack[-2]='A' → yes that's WA!
            stack[-3] = 'A'
            stack[-2] = 'C'
```
Hmm this is getting messy. Let me think differently.

Key insight: "WA" → "AC". Note the A moves left one position and W becomes C... Actually think of it as: the A stays at position i (the W at i-1 becomes... no). WA at positions i,i+1 → AC at i,i+1: W→A, A→C. So character at position i changes from W to A, and i+1 from A to C. The A at i+1 becomes C, so effectively: the 'A' shifts... hmm.

Alternative view: think of processing from the right? Let's think about which W's become C.

Observation: an 'A' at position i causes all consecutive W's immediately before it (positions i-1, i-2, ..., going left while they are W) to become... From "W^n A" → "AC" × n. So all n W's become A,C pairs. So the W's immediately preceding an A all get converted to "AC" pairs.

What about W's preceding other things? Like "WWB" stays "WWB". And "WAA": positions: WA at 1-2 → AC A = "ACA". Then no WA. So "WAA" → "ACA". Only one W converted (the one immediately preceding the A). The second A stays.

So general rule: For each 'A' at position i, the maximal run of W's immediately before it... but careful about overlapping/conversions. Let's think: consider the string. Any 'W' that is immediately followed (after some processing) by an 'A'... Hmm.

Let me think recursively. Actually let's think: the conversion of a W at position j happens iff there's a chain: W at j, then A somewhere... Let's think of it as: process the string from left to right maintaining a stack. Let's define the stack approach properly:

We process characters left to right, maintaining the "current effective string" of processed prefix, in the state where it has no WA (i.e., it's the final result of the prefix? Not exactly, because future characters could affect it — a future A can cascade into the prefix. E.g., "WW" + "A": prefix "WW" is its own final form, but with A it becomes "ACAC". So the prefix state matters: we need to know the stack, where the stack is the "reduced" form of the prefix, and the cascade happens when A is pushed.

So stack invariant: no "WA" substring in the stack. Push c:
- If c != 'A': just push it. Could it create WA? WA requires c=='A'. So no new WA. Good.
- If c == 'A': if stack top is 'W', we pop it and push 'A','C'? But that breaks invariant potentially (as seen). Let's think about what's right.

Hmm, when we push 'A' onto a stack whose top is 'W': The stack, before, ends with ...W. Now the effective string is ...W A. The leftmost occurrence to process: within the whole current string, leftmost WA. The stack already has no WA, and the prefix's reduction... Hmm, but actually the stack we maintain is the final reduced form? Let's test: is the reduced form of a prefix unique/independent of order? The prefix "WW": reduced is "WW". Prefix "WWA": reduced "ACAC". Prefix "WWAA": reduced "ACCA". Prefix "WWWAA"? Let's compute: "WWWAA" → leftmost WA at 3-4 → "WWAC" + "A" = "WWACA" → leftmost WA at 2-3 → "W" + "AC" + "CA" = "WACCA" → WA at 1-2 → "AC" + "CCA" = "ACCCA". Hmm.

So the reduced forms: "WWW" then "A" appended gives "W" + "ACAC"? Let's see: from "WWWAA" we got "ACCCA". Interesting: it's like each W... hmm: "WWWAA": answer "ACCCA". Let's check with stack logic: stack [W], [W], [W], then A: k=3 consecutive W's on top → but answer should be... If we did "AC"*3 = "ACACAC" then push A → "ACACACA" which is wrong (expected "ACCCA" for full string "WWWAA").

So the cascade isn't simply repeating. Let's re-derive: When we push 'A' onto stack ending in 'W' (top), the whole thing must be reduced. The correct reduction: hmm.

Let's think about it more carefully with the actual leftmost-first rule and think about what invariant holds.

Alternative known solution: I recall this is AtCoder ABC 158? Let me think... "WA" → "AC"... I believe this is from AtCoder Beginner Contest 175? Hmm. Or maybe it's "Typical" problem. Let me just think of an efficient algorithm.

Let me think about the process in terms of a stack where we track counts.

Let me define: after processing prefix, the stack has form: some characters, then possibly a run of W's at the end? Let's check: "WWAA" reduced = "ACCA" - no W's. "WAWWA": Let's compute the reduction. "WAWWA" → leftmost WA at 1-2 → "AC" + "WWA" = "ACWWA" → leftmost WA at 4-5 → "ACW" + "AC" = "ACWAC" → leftmost WA at 3-4 → "AC" + "AC" + "AC" = "ACACAC". Hmm, "ACACAC" — 3 pairs from 3 W's and 2 A's? Original "WAWWA" had 3 W's and 2 A's; result has 3 A's and 3 C's. Each W → AC. Interesting.

Hmm, in general each W in the final result is a W that never had an A cascade into it. Let's think: total count. Each conversion W→A keeps length same.

Let me think about the structure. Claim: The final string is determined by: scan the original string, and a 'W' at position j is converted to "AC" if ... hmm.

Let's think about the process differently. Consider the string as a sequence. Think of "A" as an annihilator that eats the W before it.

Let's think about small cases and find pattern. Let me write out reduction mentally... Actually, let me reason about a cleaner characterization.

Consider the transformation: WA → AC. Think of each character as a token. In the final string, there's no WA. 

Let me think about the "stack" reduction and prove the invariant that the reduced prefix always has the form: X^k where... hmm.

Let's simulate more carefully with a proper stack rule and figure out the right rule.

Rule attempt: stack holds reduced prefix. When pushing 'A':
- Let m = number of trailing 'W's in the stack (maximal run of W's at the top).
- Hmm, from "WWW" + "A" → "ACACAC"? Let's verify by direct reduction of "WWWA": earlier I computed "ACACAC" — yes, (AC)^3. Good.
- "WW" + "AA": first A: stack "WW" + A → (AC)^2 = "ACAC". Then push A: "ACACA". But direct reduction of "WWAA" = "ACCA". Contradiction!

Hmm, so the reduced form of prefix "WWA" is "ACAC", but the reduced form of "WWAA" is "ACCA". That means the reduced prefix isn't monotone — appending a character can "un-reduce" earlier characters? That's because reduction of a string isn't a local operation... Wait, is the reduced form of a prefix unique regardless of order? Let's check "WWAA" with a different order: occurrences: WA at positions 2-3. Also WA... positions: W(1)W(2)A(3)A(4). WA occurs only at (2,3). Replace → W(1) A C A → "WACA". WA at (1,2) → "ACCA". Yes unique here since only one occurrence at each step.

And prefix "WWA" → "ACAC". Then to get "WWAA" we'd need "ACAC" + "A" → but that gives "ACACA", which is different from "ACCA"! So the reduction of a string is NOT confluent in general?! Let's check: "ACACA" contains no WA, so it's reduced. And "ACCA" is reduced. Both derived from "WWAA"? But "ACAC"+"A" is not derived from "WWAA" — the point is reduction of a prefix isn't well-defined as a "state" because reduction depends on future characters. Right — the reduced form of "WWAA" isn't the reduced form of "WWA" plus 'A'. Because "WWA" reduces to "ACAC" but the intermediate state of "WWAA" during the process was "WACA", not "ACAC". The order matters! The problem specifies leftmost-first, so intermediate states differ.

OK so we need to be careful. Leftmost-first processing.

Hmm, but is the final answer well-defined (confluent)? The problem says "It can be proved under the constraints of this problem that this operation is repeated at most a finite number of times." That's a weird statement (it says finite, presumably about termination). Let's assume the answer is well-defined (I believe this rewriting system is confluent... let's test: "WWAA": alternative orders? Only one WA at a time each step, so deterministic. Let's find a string with two non-overlapping WAs: "WAWA": leftmost first: "ACWA" → "ACAC". Rightmost first: "W AAC" = "WAAC" → "ACAC". Same. Good.

Hmm, but consider "WAWWA"? Let's do leftmost first: WA at (1,2) → "ACWWA" → WA at (4,5) → "ACWAC" → WA at (3,4) → "ACACAC". Rightmost-first: "WAWWA": WA at (4,5) → "WAWAC" → WA at (1,2) → "ACWAC" → WA at (3,4) → "ACACAC". Same. Seems confluent (this is a terminating rewriting system; it might be locally confluent).

Let's check local confluence: overlapping critical pairs: WA and WA can't overlap. Hmm, WA at (i,i+1) and another WA: they can't overlap since W≠A. So the system is left-linear and non-overlapping?? Actually the rule WA→AC: LHS "WA", can two copies overlap? Positions i..i+1 and i+1..i+2 would require S[i+1]='A' and S[i+1]='W', contradiction. So the rule has no critical pairs — it's orthogonal (left-linear, no overlap), hence confluent. So the result is unique regardless of order. 

So the answer is unique. So there must be an efficient way to compute it. But my stack simulation of "WWAA" showing "WACA" then "ACCA" — a stack-based left-to-right reduction would need to handle that. The problem: when we push A onto a stack ending in W, the reduction cascade happens leftwards, and the result depends on more than the stack? Let's check: stack = [W, W] representing "WW", push A → cascade: the WA at top: positions 2,3 → replace → [W, A, C] → now WA at (1,2) → [A, C, C]. Result "ACCA". So the cascade goes leftwards through the trailing W's. In "WWW" + A: stack [W,W,W], push A → [W,W,A,C] → [W,A,C,C] → [A,C,C,C]. So result is A followed by C's? Hmm: [A,C,C,C] = "ACCC". But direct reduction of "WWWA" I computed as "ACACAC". Let me redo that: "WWWA". WA occurs at (3,4). Replace: "WW" + "AC" = "WWAC". WA occurs at (2,3). Replace: "W" + "AC" + "C"? No wait: "WWAC": positions 1=W,2=W,3=A,4=C. WA at (2,3). Replace positions 2-3 with AC: "W" + "AC" + "C" = "WACC". Then WA at (1,2): "AC" + "CC" = "ACCC". 

Earlier I made an arithmetic error ("WWAC" → I said "W"+"AC"+"AC" wrongly). So "WWWA" → "ACCC". OK good, matches the cascade stack.

So cascade rule: pushing A onto stack with k trailing W's: the rightmost WA is replaced giving AC, then next A (the newly created one at position -2) cascades left: replace W at -3 with A and the A at -2 with C... Let's think: stack ...W W W, push A: ..., W, W, A → we get ..., W, A, C (replace rightmost WA), then the A at position -2 with W before it at -3: ..., A, C where -3 becomes A and -2 becomes C: so ..., A, A?? Hmm let me index: stack = [W1, W2, W3, A]. Replace (W3,A) → [W1, W2, A, C]. Now WA at (W2, A): replace → [W1, A, C, C]. Now WA at (W1, A): replace → [A, C, C, C]. Result: "ACCC".

So generally: pushing A onto a stack with k trailing W's: result is: the k W's are replaced by... hmm: [W1..Wk] + A → we get A at position 1, then C's. Let's see: [W1, A] → [A, C]. k=1: "WA" → "AC". k=2: "WWA" → "ACC". k=3: "WWW A" → "ACCC". Yes! So the result is A followed by k C's? Let's verify k=2 with direct: "WWA" → WA at (2,3) → "WAC" → WA at (1,2) → "ACAC". Hmm! That contradicts.

Wait: "WWA": WA occurs at (2,3). Replace → W + "AC" = "WAC". Then WA at (1,2) → "AC" + "C" = "ACC". Yes! "AC" + "C" = "ACC". I mistakenly wrote ACAC before. So "WWA" → "ACC". And the sample says "WWA" → "ACC". ✓. And sample 1: "WACWA" → "ACCAC" ✓.

Great, so: k trailing W's + A → "A" + "C"×k. That matches the cascade stack.

Now what about "WWAA"? Stack [W,W], push A → [A, C, C]... wait using the rule: k=2 trailing W's, push A → replace trailing WW with "A"+"C","C" → stack = [A, C, C]. Then push A → top is 'C', just push → [A, C, C, A] = "ACCA" ✓ matches.

And "WWWAA" → push A: [A,C,C,C], push A → [A,C,C,C,A] = "ACCCA" ✓ matches my manual computation.

Now: what about pushing 'W' onto a stack? If the stack's top is... 'W' pushed just appends. No WA created. But does the pushed W combine with previous characters? WA needs W then A; the W is at the end, so no.

And pushing 'A' when top is not 'W': just push A. But careful: pushing A after... the A could form WA with the element below? No, WA requires W immediately before A. The element below the new A is not 'W' (since top isn't W... wait, the new A is pushed at the top; the character before it is the old top, which isn't 'W'). So fine.

But hold on — when we push A and there are k trailing W's, the cascade converts all k W's to C's, and prepends an A. But could there be further cascading with elements before the trailing W run? Before the run is some character X ≠ 'W' (by maximality of the run) — actually X could be 'A' or other letter. The cascade ends with the A at the position of the first W of the run. The character before is X. Is X + A a WA? That would need X='W', but the run is maximal so X≠'W'. But X could have been changed... no, X is unchanged. However, hmm: could X be a 'W' that was itself part of a cascade? No, cascaded W's become C.

Wait, but there's a subtlety: what if X is 'A' and... no, WA needs W then A.

Hmm, but also: after we push A and cascade, the new stack ends with 'C'. Next character pushed: if 'W', appends fine. If 'A', top is 'C' not W, so appends.

But wait: there's another subtlety. What about the case where we push 'W' — the stack top might be 'A', forming "AW", fine. Then push 'A' → cascade over the trailing W (just that one W) → "AA"? Let's check: "WAA": stack [W], push A → cascade k=1 → [A, C], push A → [A, C, A] = "ACA". Direct: "WAA" → WA at (1,2) → "AC"+"A" = "ACA" ✓.

Great, so the stack algorithm:
```
stack = []
for c in s:
    if c == 'A' and stack and stack[-1] == 'W':
        k = 0
        while stack and stack[-1] == 'W':
            stack.pop()
            k += 1
        stack.append('A')
        stack.extend(['C']*k)
    else:
        stack.append(c)
```
Wait, but careful: if c == 'A' and stack top isn't W, we push 'A'. But then could there be a WA formed? No.

Hmm, but wait: is this correct in all cases? Consider what happens with the leftmost-first order vs. our stack which effectively processes... Well, since the system is confluent, the order doesn't matter for the final result, but our stack computes the final result of each prefix, which is fine because... hmm, actually is it? The final result of the whole string: since reduction is confluent and terminating, and the rewriting is "local" in the sense that reductions within a prefix followed by reductions... Hmm, we need: reduce(prefix) then reduce further with remaining characters = reduce(whole string). Since the system is confluent and each step only affects a bounded region... Actually, the concern: our stack maintains the fully reduced prefix. Then we append the next character. Since the current stack is fully reduced (no WA) and appending 'A' where the preceding is not W creates no WA, and if preceding is W... but by invariant, the reduced stack has no WA, so preceding can't be W when we push A. Wait — the invariant says the stack has no "WA" substring, so if we push 'A', the top can't be 'W'. Contradiction with the cascade branch!

Hmm, right. So the stack after full reduction has no WA, so pushing A never triggers cascade. So the cascade branch would never trigger! That means our stack model is inconsistent: the stack is not the fully reduced prefix in general.

Hmm. Let's re-examine. "WW" is reduced (no WA). Push A → we get "WWA" which is not reduced; we then reduce it fully to "ACC". Then push A → "ACCA" (reduced). So the stack does hold the fully reduced prefix at each step. And the cascade happens because pushing A onto the reduced prefix "WW" creates "WWA" which contains WA — right, because the appended A creates a new WA with the existing top W. So the invariant "stack has no WA" holds after processing each step, but during a step, appending A to a stack ending in W creates WA which we must reduce — and the reduction cascades left through the trailing W run.

OK so the algorithm: after pushing A (conceptually), reduce. The cascade: as computed, k trailing W's + A → A + C^k. Good, and I verified with examples. But is the cascade correct in general? Let's verify by an example where the stack before has something like "ACA" then W's then A. E.g., string "ACAWWA": stack processing: A → [A]. C → [A,C]. A → top is C, push → [A,C,A]. W → [A,C,A,W]. W → [A,C,A,W,W]. A → cascade: k=2 → [A,C,A] + "A" + "CC" = [A,C,A,A,C,C] = "ACAACC". Direct reduction of "ACAWWA": WA at (5,6) → "ACAW"+"AC" = "ACAWAC"; WA at (4,5) → "ACA"+"AC"+"C" = "ACAACC". ✓.

Another: "AWWAA": stack: A → [A]; W → [A,W]; W → [A,W,W]; A → cascade k=2 → [A] + [A,C,C] = "ACCA"; then A → [A,C,C,A] = "ACCA". Direct: "AWWAA" → WA at (3,4) → "AW"+"AC"+"A" = "AWACA"; WA at (1,2) → "AC"+"ACA" = "ACACA". Hmm! That's different: my stack gives "ACCA", direct gives "ACACA".

Let me redo. "AWWAA": characters A(1) W(2) W(3) A(4) A(5). WA occurrences: (2,3)? No — (2) is W, (3) is W: not WA. (3,4): W,A → yes WA. So leftmost WA is at (3,4). Replace → A W A C A = "AWACA". Then WA at (2,3): W(2), A(3) → yes. Replace → A + "AC" + "CA" = "AACCA". Then no WA. Result "AACCA".

My stack: [A], push W → [A,W], push W → [A,W,W], push A → cascade: trailing W run has k=2 → replace with A,C,C → stack = [A, A, C, C] = "AACCA". ✓ (I made an error above by forgetting the initial A). Then push A → [A,A,C,C,A] = "AACCA". ✓.

Great. So the stack algorithm works. Let me double check the cascade logic once more with a tricky case: stack ends with W's and we push A: e.g., stack = [W] and string "WA" → [A,C] ✓. stack = [W,W], "WWA" → [A,C,C] ✓ (sample 2: "WWA" → "ACC" ✓).

Now, is the cascade always exactly "A + C^k"? Let's prove: the reduction of W^k A (preceded by X, X≠W... actually the preceding content doesn't matter for the cascade as long as it doesn't create WA): the reduction: W^k A → leftmost WA is at position (k-1, k) in this substring (the last W and the A) — but careful, leftmost overall in the string: preceding content has no WA (invariant), so the leftmost WA in the whole string is the one at the end. So we replace: W^{k-1} + AC → now the string ends with ...W^{k-1} A C. Leftmost WA: if k-1 ≥ 1, the WA formed by the last W of W^{k-1} and the A → replace → W^{k-2} + A C C. Continue: eventually W^0 A C^k = A C^k. And the A at the front: is there WA formed with the preceding character? The character before the first W is X ≠ 'W' (maximality) or nothing. So no. ✓.

Wait, but during the cascade, the intermediate strings end with A, and each step's leftmost WA is the one we identified. But we need to ensure that during the cascade, the "leftmost WA" is indeed the cascade one, not one in the prefix — but the prefix is unchanged and has no WA. ✓.

So the algorithm is O(n). Let's implement:

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    res = []
    for c in s:
        if c == 'A' and res and res[-1] == 'W':
            k = 0
            while res and res[-1] == 'W':
                res.pop()
                k += 1
            res.append('A')
            res.extend('C' * k)
        else:
            res.append(c)
    print(''.join(res))

main()
```

Hmm, but note: pushing 'C'*k to a list, then extend. The while loop pops all trailing W's — amortized O(n) total since each W is popped once. Good.

Wait, one issue: the 'A' we push — after pushing 'A', could it form WA with something before? The element before is not 'W' (we popped all trailing W's). So fine.

Also consider: what if the character is 'A' and stack is empty → just push.

Let me double check with sample 1: "WACWA": 
- 'W' → [W]
- 'A' → top is W → pop (k=1) → [] → append A → [A] → extend C → [A,C]
- 'C' → [A,C,C]
- 'W' → [A,C,C,W]
- 'A' → top W → pop (k=1) → [A,C,C] → append A → [A,C,C,A] → extend C → [A,C,C,A,C] = "ACCAC" ✓.

Sample 2: "WWA" → [W],[W,W],[A: k=2 → [A,C,C]] = "ACC" ✓.
Sample 3: "WWWWW" → "WWWWW" ✓.

Edge: reading input — use sys.stdin.read().strip() to be safe.

Let me also consider whether there's a simpler characterization: the answer for each A: it turns everything... anyway.

Let me also double-check a tricky case: "AWA" → stack: [A], [A,W], then A: pop W (k=1) → [A] → append A → [A,A] → extend C → [A,A,C] = "AAC". Direct: "AWA" → WA at (2,3) → "A"+"AC" = "AAC" ✓.

"WAW" → [W], A → cascade k=1 → [A,C], W → [A,C,W] = "ACW". Direct: WA at (1,2) → "AC"+"W" = "ACW" ✓.

Great. Also handle potential trailing whitespace/newlines. Use input().strip() but string could be long — fine.

Final code.
</thinking>

## Analysis

Since the rewriting rule `WA → AC` has no overlapping copies (the letters W and A differ), the rewriting system is orthogonal, hence **confluent**: the final string is unique regardless of the order of operations.

This lets us build the answer with a stack:

- Push every character except a special case.
- When we push `A` and the stack top is `W`, a `WA` occurs and must be reduced. The reduction cascades: if there are `k` trailing `W`s in the stack, then `W^k A` reduces step by step (each step the leftmost `WA` is the newly created one at the end):
  - `W^k A → W^{k-1} A C → W^{k-2} A C C → … → A C^k`
  
  So we pop all `k` trailing `W`s and append `A` followed by `k` `C`s. (The character before the `W` run isn't a `W`, by maximality of the run, so no further cascade is possible.)
- Otherwise just append the character.

Verification with samples:
- `WACWA` → `[W]` → `A` triggers cascade k=1 → `[A,C]` → `[A,C,C]` → `[A,C,C,W]` → cascade → `ACCAC` ✓
- `WWA` → cascade k=2 → `ACC` ✓
- `WWWWW` → `WWWWW` ✓

Each `W` is popped at most once, so the algorithm is O(n), fine for n = 3·10⁵.

```python
import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    s = data[0]
    res = []
    for c in s:
        if c == 'A' and res and res[-1] == 'W':
            k = 0
            while res and res[-1] == 'W':
                res.pop()
                k += 1
            res.append('A')
            res.extend(['C'] * k)
        else:
            res.append(c)
    sys.stdout.write(''.join(res) + '\n')

main()
```