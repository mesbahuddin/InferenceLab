<thinking>
Simple stack approach: iterate chars, push; if top two are 'W','A', replace with 'AC'. That gives leftmost replacement order correctly? Standard solution: use stack, when we see 'A' and previous two form 'W'+'A'... Actually push char c; if len>=2 and s[-2]=='W' and s[-1]==c=='A', pop two and append 'AC'.

This yields correct result.

Wait: does the stack approach produce leftmost-first order correctly? Known AtCoder problem ABC 234? Actually it's ABC 213? It's "WA" problem — typical solution is stack. Yes, works.

Let's verify "WWA": push W -> [W]; push W -> [W,W]; push A -> [W,W,A], top two W,A -> replace -> [W, A, C]; now top two are W,A -> but we only check once. Need loop while. So use while loop after push.

[W,A,C] -> top two W,A -> pop -> [A,C]... wait pop two gives [W], then append 'AC' -> [W,A,C]... hmm. Let's do carefully: stack = [W,W,A]. top two are W and A → pop 2 → stack [W], append A, C → [W,A,C]. Now check again: top two W,A → pop → [], append A,C → [A,C]. Good, final "AC" ... but expected output "ACC". Hmm, expected ACC. Let me redo: original "WWA" → replace leftmost WA: positions 2-3 → "WAC" → then positions 1-2 → "ACC". So result is "ACC". My stack trace gave [A,C] which is wrong.

Let me recheck: stack [W,W,A]: top two are stack[-2]=W, stack[-1]=A. Replace with AC means remove those two and add "A","C": stack becomes [W, A, C]. Then check top two: stack[-2]=A, stack[-1]=C — not WA. So loop stops. Result "WAC"? Wait [W,A,C] top two are A and C. Right, I mis-indexed earlier. Result "WAC", but expected "ACC". Hmm, so the leftmost-first rule differs.

The problem says replace leftmost occurrence each time. "WWA": occurrences: WA at index 1 (0-based). Only one occurrence. Replace → "WAC". Then occurrence at index 0 → "ACC". So answer ACC.

Stack approach gives WAC — wrong. So order matters differently. Actually the correct simulation: repeatedly replace leftmost. Let's think: leftmost-first processing. Hmm.

Think of it as: the process replaces leftmost WA. Consider processing string left to right with a stack... but "WWA" the leftmost-first causes the earlier W to be consumed later.

Alternative approach: simulate directly but efficiently. Leftmost occurrence of WA at position i, replace with AC, giving new string. Then next leftmost occurrence: it could be at i-1 (if s[i-1]=='W', now s[i-1..i] = "WA" formed? new string at positions i-1,i is W,A → yes WA). Actually after replacement, the string becomes prefix + "AC" + suffix. Occurrences of WA in new string: those entirely in prefix (before i-1), the one at i-1 (if prefix ends with W), and those in suffix. The leftmost one: if prefix ends with 'W', that's at i-1, which is leftmost among remaining? Occurrences in prefix before i-1 — there were none (leftmost was i). So the new leftmost is at i-1. Then replace again: prefix' = prefix[:-1] + "AC" → and we get "A" at i-1, C at i, plus the previous A,C at i+1,i+2... So W^k A pattern: k W's followed by A becomes ... let's see "WWA" → k=2 → result "ACC"? WWA → WAC → ACC. For k=3: "WWWWA" → "WWWAC" → "WWACC"? Let's simulate: WWWWA, leftmost WA at index 3 → WW,WAC... string becomes "WWWAC" (indices 0,1,2 = W,W,W; 3=A,4=C). Leftmost WA at index 2 → "WW" + "AC" + "AC" = "WWACAC". Then no WA. So k W's + A → W^(k-2) A C A C for k>=2. For k=1: "WA" → "AC".

Hmm, that's the leftmost-first simulation. But is that efficient? Each replacement is O(n). Number of replacements could be O(n) in worst case? For example "WWWW...WA" gives n-... total replacements ~ n. But general string: could be many. Let's think about total number of operations. Each operation replaces WA with AC — length constant. Hmm, could be O(n^2)? Consider "WAWAWA..." — leftmost: WA at 0 → "ACAWA"? Wait "WAWA" → leftmost at 0 → "AC"+"WA" = "ACWA" → then WA at index 2 → "ACAC". 2 ops for length 4. Generally n/2 ops for n/2 WAs, each O(n) if using string slicing. With n=3e5 and 1.5e5 ops each O(n) → too slow maybe (3e5*1.5e5 = 4.5e10). Need smarter.

But careful: is leftmost-first the same as some stack-based rule? Let's think again. Note "WA" → "AC". Consider processing right-to-left greedily: the rightmost WA replaced first? Let's check "WWA": rightmost occurrence at index 1 → "WAC" → then index 0 → "ACC". Same. In general, order might not matter for the final result? Let's check: does the final result depend on the order? Consider "WWWA": leftmost-first gives WWACAC (computed above). Rightmost-first: WWWA → WW(WA→AC) = "WWAC" → then WA at index1 → "W"+"AC"+"AC"? Wait "WWAC": occurrences: index1 (W,A) → replace → "W"+"AC"+"C"? No: "WWAC" = W W A C. Replace positions 1-2 with "AC": "W" + "AC" + "C" = "WACC". Then no WA. Result "WACC". Different from leftmost-first "WWACAC"!

Let me recheck leftmost-first for WWWWA: S = W W W W A (indices 0..4). Occurrence of WA: indices 3,4. Leftmost (only) → replace: W W W A C. Now occurrences: indices 2,3 → replace: W W A C A C. Now occurrences: indices 1,2 → replace: W A C A C A C? Wait "WWACAC": index0=W,1=W,2=A,3=C,4=A,5=C. Occurrence at 1,2 → replace with AC: "W" + "AC" + "AC" + "AC" = "WACACAC". Then occurrence at 0,1 → "AC"+"AC"+"AC"+"AC" = "ACACACAC". Hmm I made a mistake before. So k=4 W's + A: let's recompute pattern.

k=1: WA → AC (length 2).
k=2: WWA → WAC → ACC (length 3).
k=3: WWWA → WWWAC → WWACAC? Let's do: WWWAC (W W W A C). Occurrence at index 2,3 → replace: W W + AC + AC = WWACAC. Then occurrence at index 1,2 → W + AC + AC + AC = WACACAC. Then occurrence at 0,1 → ACACACAC. Hmm so WWWA (k=3) → ACACACAC? Let me recheck the k=2 case: WWA (W W A). Occurrence at index 1,2 → W + AC = WAC. Occurrence at index 0,1 → AC + C = ACC. Then no occurrence. Length 3.

So for k=1: AC. k=2: ACC. k=3: WACACAC? That seems inconsistent. Let me redo k=3 carefully.

S = "WWWA" (W,W,W,A). Only occurrence of "WA": indices 2,3. Replace → W,W,A,C = "WWAC". Occurrences of WA in "WWAC": indices 1,2. Replace → W, A,C, C = "WACC". Occurrences in "WACC": none. So result "WACC".

I made an error earlier. Good. So k=3 → WACC.

k=4: WWWW A → WWWWAC? No: replace indices 3,4 → W W W A C = "WWWAC". Then occurrence at 2,3 → W W A C A C = "WWACAC". Then occurrence at 1,2 → W A C A C A C? "WWACAC" indices: 0=W,1=W,2=A,3=C,4=A,5=C. Occurrence at 1,2 → replace → W + AC + AC + AC? The string is prefix (index0: W) + AC + rest after index2 which is "ACAC". So "W"+"AC"+"AC"+"AC"? No — replacing indices 1,2 with "AC": result = s[0] + "AC" + s[3:] = "W" + "AC" + "CAC" = "WACCAC". Then occurrences? "WACCAC": W,A,C,C,A,C — WA at 0,1 → replace → "AC" + "CAC" = "ACCAC". Hmm wait s[0]+s[1:] : replacing indices 0,1 with AC → "AC" + s[2:] = "AC"+"CCAC" = "ACCCAC". No WA. Result "ACCCAC".

Hmm, so leftmost-first for k=4 gives "ACCCAC"? Let's verify by an alternative order for k=4 to see whether order matters. Rightmost-first: WWWW A → W W W A C → WW W? Let's do: "WWWAC" → rightmost WA at 2,3 → W W A C A C = "WWACAC" → rightmost WA at 1,2 → W A C A C C? = s[0] + "AC" + s[3:] = "W"+"AC"+"CAC" = "WACCAC" → rightmost WA at 0,1 → "AC"+"CAC" = "ACCAC"? wait s[2:] = "CCAC"? "WACCAC" indices 0=W,1=A,2=C,3=C,4=A,5=C. Replace 0,1 → "AC" + s[2:] = "AC"+"CCAC" = "ACCCAC". Same. OK order might not matter (confluence?). Let's think: is the rewriting system confluent? Rule WA → AC. Overlaps: WA and A... rule LHS "WA", can it overlap itself? "WAWA" — no overlap with itself (W≠A at start of second). So the rule is non-overlapping (no critical pairs from self-overlap). Non-overlapping rewriting systems... leftmost vs rightmost may still differ in general? For a length-preserving rule with no self-overlap, hmm. Actually for non-overlapping rules the reduction strategy can matter in general but here... Let's just think of an approach that directly simulates but efficiently.

Better approach: think about it as a stack processing from right to left? Let's think differently.

Alternative known problem: AtCoder ABC ... Let me recall. "WA" problem... This looks like AtCoder ABC 2022 problem "Typical Path Problem"? No. Hmm, there's AtCoder ABC "WA" ... Actually I recall a problem where the answer involves a stack processing left to right and the replacement rule "WA"→"AC" but with the observation that leftmost-first is equivalent to processing greedily.

Let's think about the structure. Note: WA → AC. Think of each 'A' as an "agent" moving left through W's? Actually replacing WA with AC: the A moves left one position, and a C is left behind... no wait, W is replaced by A and A becomes C. Hmm: "W A" → "A C". So the pair becomes A C: the W becomes A, and A becomes C. Think of it as a token moving left? Alternatively think of C's being produced.

Let's think about what the final string looks like. Let's compute the result with a stack approach that handles the leftmost-first correctly. Let's simulate left to right with a stack where we consider each 'A' and how many W's immediately precede it in the current string.

Consider processing from right to left with a stack? Hmm.

Let's think about the pattern for a run of k W's followed by A (isolated by non-W non-A, or start):
k=0: "A" → "A".
k=1: "WA" → "AC".
k=2: "WWA" → "ACC".
k=3: "WWWA" → "WACC".
k=4: "WWWWA" → "ACCCAC"? Let's double check by a direct simulation mentally with smaller: hmm, let me trust but verify k=4 via a different method (maybe brute force mentally is error prone). Let's write recursion: define f(S) = result.

Let me consider the string as: X + W^k A where X has no trailing W... Actually let's think recursively about general leftmost-first:

Process: find leftmost WA. Hmm.

Alternatively, think about a stack-based algorithm: process characters left to right, maintain a stack of processed characters with the invariant that the stack contains no "WA" and represents the correct final result of the prefix... but that's not valid because later A's can consume earlier W's from the stack.

Let's think: maintain stack. When we see 'A', it may pair with preceding W's on the stack. Each 'A' pairs with exactly one 'W'? From "WWA"→"ACC": two W's, one A: one W consumed... In "WACC" (k=3), one W remains, so only one W consumed. Hmm, the number of W's consumed by an A is either 0 or 1? From k=2: WWA → ACC: one W consumed (W^1 left) → result "A C" then "C"? Let's see: "WWA" → "ACC": W's remaining: 0. Hmm, two W's, result has no W. k=3: "WWWA" → "WACC": one W remains.

Let me just write a brute force and think about the pattern properly. Actually let me think about it in terms of a simple simulation with efficient data structures.

Key insight attempt: The process: repeatedly replace leftmost WA. Equivalent to: for each A in the string (scanning from left to right? or...), if it has a W immediately before it in the current state, replace.

Let's think about the reverse: think of C's. Hmm.

Let me think of a cleaner characterization: consider the string and think of it as a sequence. Since WA→AC has no self-overlap, the rewriting is "orthogonal"/non-overlapping? Two rules instances can overlap only if LHS overlaps itself — it doesn't ("WA" and "WA" can't overlap since W≠A... check: overlap of "WA" with "WA": shift 1: "W" vs "A" mismatch; shift by 0 same). So the rewrite system is non-overlapping, meaning the redexes are "parallel-closed"? Non-overlapping means any two redexes are disjoint, hence the result of the rewriting is... hmm, not necessarily unique because after one rewrite new redexes may appear. But here: after rewriting WA→AC, do new redexes appear? New string contains A and C. WA redex needs a W before an A. The A created at position i could form WA with the character before it if that's W. So new redexes do appear (the "W A" at position i-1 if s[i-1]=='W').

Hmm. Non-overlapping (orthogonal) systems are confluent if terminating (Newman's lemma doesn't need... actually orthogonal term rewriting systems are confluent). Yes! A term rewriting system where rules have no critical pairs (no self-overlap here) — for string rewriting, non-overlapping string rewrite systems are confluent. Since WA has no self-overlaps, there are no critical pairs, so the system is confluent (Newman's lemma applies for terminating orthogonal systems). So the normal form is unique regardless of strategy! Great — that means my earlier discrepancy was a computation error, and any strategy works.

Let me verify with k=3 with rightmost and leftmost — both gave WACC. Let's verify with a stack approach on a small case where stack fails. Earlier stack gave for "WWA": stack [W,W,A]: top two W,A → replace → [W,A,C] → top two A,C, stop → "WAC". But actual answer "ACC". So the stack (rightmost-ish? no, it's some strategy) gives WAC which is not normal. Because "WAC" still contains WA! So stack must loop... after [W,A,C], top two are A,C, so no further reduction detected, but the WA at indices 0,1 exists in [W,A,C]. My check only looks at the top two. So the stack approach is broken.

Correct stack approach: after pushing A, we need to handle cascading. Let's think: process left to right, stack. When pushing 'A': it will consume a preceding W if present at the top of stack. But consuming creates 'A' at that position, which might consume another W before it, cascading. Actually the cascade: W W A: A consumes top W → gives ...A C, then the A created can consume the next W... but wait, after A consumes W at top and becomes C, and A moves to that position: stack becomes [..., W, A, C]. Then the new A at position with W before it → can consume: [..., A, C, ...] wait but then the C after... Hmm the rule replaces "WA" with "AC", so if stack is [W, A, C] and we consider positions 0,1 = W,A → replace → [A, C, C]? Let's recompute: [W,A,C], replace indices 0,1 with A,C → [A,C,C]. So [W,W,A] → [W,A,C] → [A,C,C] = "ACC". ✓. So we need cascading: after replacement, check the pair again at the new position.

So the algorithm: process left to right with stack; when pushing a character c, while len(stack)>=2 and stack[-2]=='W' and stack[-1]=='A'... hmm, but the trigger is pushing 'A'. Let's think: after pushing 'A', if stack[-2]=='W', then replace stack[-2:] = ['A','C'], then now stack[-2] might be 'W' again and stack[-1] is 'A' → loop again. But careful about infinite loops: each iteration reduces W count by 1, so terminates.

Wait, but after replacing stack[-2:] = ['A','C'], stack[-1] = 'C', so the pair (stack[-2], stack[-1]) = (?, 'C') is never WA. So we need: after the replacement, the new A is at position -2, and the char before it might be W. Then the pair is (W, A) at positions -3,-2 → replace those two with A,C → stack becomes [..., A, C, C]. Hmm, so the pattern: each iteration moves the A left by one.

Alternative formulation: process the stack as: when we push 'A', pop 'W' if top is 'W' — result: push 'A', push 'C'? That's exactly replacing WA with AC (W removed, A pushed, then C pushed). Then the A we pushed can again consume the new top W: while stack and stack[-1]=='W': pop W, push 'A', push 'C'. Hmm, but that would consume all preceding W's. For "WWA": push W → [W]; push W → [W,W]; push A: top is W → pop, push A, push C → [W, A, C]; top is W → pop, push A, push C → [A, C, C] = "ACC". ✓ For "WWWA": push W,W,W → [W,W,W]; push A → pop, push A, C → [W,W,A,C]; top is W → pop, push A, C → [W,A,C,C] = "WACC". ✓ matches.

But wait — is consuming all preceding W's correct? Each A consumes exactly one W (repeatedly due to cascade). Hmm, but does the cascade always continue? After the first replacement, the A is at the top-ish... Let's check "WAWA": push W → [W]; push A: top is W → pop, push A, C → [A,C]; push W → [A,C,W]; push A: top is W → pop, push A,C → [A,C,A,C] = "ACAC". Brute: "WAWA" → leftmost WA at 0 → "ACWA" → WA at 2 → "ACAC". ✓

Check "WA": push W → [W]; push A → pop, push A, C → [A,C] = "AC" ✓.

Check "WWWWW" → "WWWWW" (no A) ✓.

But is the greedy "each A consumes as many W's as possible via cascade" correct? The cascade continues while the top of stack is 'W'. But is that always the correct simulation? Since the system is confluent and this strategy is a valid rewriting sequence (each step is a valid application of the rule — we need to check that at each step we're applying the rule to an actual occurrence of WA, which we are), the result is the normal form. But careful: is the strategy guaranteed to reach a normal form (no WA left)? At the end, the stack could contain "WA"? When we push 'A' we ensure it doesn't create WA at the boundary. But what about pushing 'W' after something? Pushing W doesn't create WA (needs A after W). Within the stack, invariant: no WA substring ever (we maintain). Hmm, but when we push a character that's not A/W... e.g., pushing 'B': could it create WA with stack top? No. So invariant: stack has no "WA" substring → final answer is normal form. And by confluence, it's THE answer.

Wait, one more: when we push 'A' and cascade, is each step a valid rewrite? Stack ...W A C (after first step) — we then pop W and push A, C: that means the stack ...W,[A,C] → ...[A,C],[A,C]. Original string ... W A C ... The rewrite applied to WA at positions (W, A) → A C giving ... A C C ... ✓ valid.

Great. Also, do we need to handle the case where pushing 'A' and the top is 'W' but... always valid.

So algorithm:
stack = []
for c in S:
    if c == 'A':
        while stack and stack[-1] == 'W':
            stack.pop()
            stack.append('A')
            stack.append('C')
        stack.append('A')
        # wait order: we need WA → AC. If stack top is W, we pop W and push A then C, and the pushed A may again cascade.
    else:
        stack.append(c)

Hmm, careful with structure: if c=='A' and stack[-1]=='W': the W and A become A,C. So pop W, then push 'A' (which itself is an A that may cascade with the next W below), then push 'C'. So:

if c == 'A':
    while stack and stack[-1] == 'W':
        stack.pop()
        stack.append('A')
        stack.append('C')
    stack.append('A')

Check "WWA": stack [W]; c='A': stack[-1]=='W' → pop → [W]... wait stack was [W,W]? For "WWA": after pushing W,W: [W,W]. c='A': loop: stack[-1]=='W' → pop → [W], push A, C → [W,A,C]; loop: stack[-1]=='C' → exit; push 'A' → [W,A,C,A]?? That's wrong!

Bug: the cascade pushes A and C but the trailing A push is separate. Let me restructure: the incoming 'A' is like pushing 'A' then cascading.

Let me define: push 'A': stack.append('A'). Then while len(stack)>=2 and stack[-2]=='W' and stack[-1]=='A': replace: stack[-2:]=['A','C']... i.e., pop two, push 'A', push 'C'. Then loop again.

Check "WWA": [W,W], push A → [W,W,A]. Loop: stack[-2]=W, stack[-1]=A → pop 2 → [W], push A, C → [W,A,C]. Loop: stack[-2]=A, stack[-1]=C → exit. Result "WAC" ✗. Still wrong!

Hmm. The issue: [W,A,C] contains WA at positions 0,1 which my loop doesn't catch because it only looks at the top two. But wait, that A at position 1 — after replacing, the A at position -2 should cascade further left. Let me redo: after replacing WA at positions (1,2) with AC: string = W + AC + C = [W,A,C,C]? No! Original [W,W,A]: replacing positions 1,2 with A,C gives [W] + [A,C] = [W,A,C]. That's length 3, correct since replacing 2 chars with 2 chars. Now [W,A,C] has WA at positions 0,1. Replace: [A,C] + [C] = [A,C,C] = "ACC" ✓. So my loop condition needs to check all positions, or handle properly: after the replacement, check the pair at positions (-3,-2) which is (W, A) → the new A at position -2 cascades.

Better: rewrite the cascade as: when pushing 'A', repeatedly: if stack top is 'W', pop it and instead push 'A' then 'C'... but the pushed 'A' also cascades: it will try to consume the W below. But then it pushes 'A','C', and the 'C' blocks... hmm, no.

Let me think of it as: the A moves left. State: stack + an A that wants to move left through W's. Process:

def process_A(stack):
    stack.append('A')  # the incoming A
    # now cascade: while the char before the last A is W:
    while len(stack)>=2 and stack[-2]=='W':
        # stack[-2] is W, stack[-1] is A → replace with A,C
        w = stack.pop()   # pop A
        # stack now ends with W; replace W with A, and append C after... 
        stack.pop()  # pop W
        stack.append('A')
        stack.append('C')
        # now the A we pushed is at position -2, and C at -1; the A might cascade again with the W before it, but now the C is in between... 

Hmm, this doesn't work directly because the C gets between. But actually after producing [.., W_prev, A, C], the next rewrite applies to (W_prev, A) giving [.., A, C, C]. So effectively each cascade step: consume one W, and the result is that the leftmost becomes A. So overall: if there are m consecutive W's immediately before the A, then... For m=1: "WA" → "AC". m=2: "WWA" → "ACC". m=3: "WWWA" → "WACC". So the A consumes only one W and the rest stay? Let's check the general pattern: k W's followed by A → result?

k=1: AC (W consumed: the W became A, the A became C) → "AC": 0 W's remain.
k=2: "ACC": 0 W's remain.
k=3: "WACC": 1 W remains.
k=4: computed earlier as "ACCCAC"?? Let me recompute k=4 carefully.

S = "WWWWA" (4 W's + A). Leftmost (only) WA at positions 3,4 → "WWWAC" (W W W A C). WA at positions 2,3 → replace → "WW" + "AC" + "AC"? No: s = W W W A C; replace indices 2,3 with A,C → s[0:2] + "AC" + s[4:] = "WW" + "AC" + "C" = "WWACC". Oh I previously wrote "WWACAC" which was wrong. "WWACC". Then WA at indices 1,2 → replace → s[0:1] + "AC" + s[3:] = "W" + "AC" + "C" = "WACC". Then WA at 0,1 → "AC" + s[2:] = "AC"+"CC" = "ACCC". So k=4 → "ACCC".

Check pattern: k=1 → AC, k=2 → ACC, k=3 → WACC, k=4 → ACCC, k=5 → ? Let's guess: WWWWWA → "WWWWAC" → "WWWACC" → "WWACC"? hmm let's simulate: "WWWWWAC"? No: S="WWWWWA" (5 W's + A) → replace last two: "WWWW" + "AC" = "WWWWAC". Then WA at 3,4 → "WWW"+"AC"+"C" = "WWWACC". Then WA at 2,3 → "WW"+"AC"+"CC" = "WWACCC". Then WA at 1,2 → "W"+"AC"+"CCC" = "WACCCC". Then WA at 0,1 → "AC"+"CCCC" = "ACCCCC". So k=5 → "ACCCCC" (6 chars: A + 5 C's).

Hmm interesting: k=5 → "ACCCCC"? Let's double check with pattern: results so far: k=1: AC; k=2: ACC; k=3: WACC; k=4: ACCC; k=5: ACCCCC.

Hmm k=3 gives WACC which has a W. So the pattern is not simple. Let me think with the stack/cascade idea properly.

Observation: the process for a single A preceded by W's: the A "eats" leftward. Let's think about the stack invariant approach again but correctly.

Let's reconsider: maintain a stack such that it's the normal form of the prefix processed so far. Is that valid? The normal form of a prefix might still allow later characters to interact? Later characters are appended after; a rewrite in the prefix's normal form... Since rewrites only affect positions within the prefix... hmm, but the normal form of prefix P: nf(P). Then nf(P + c) — is it determined by nf(P) and c? Since the rewrite system is length-preserving and non-overlapping, and the whole string's normal form restricted to prefix positions... Actually since rewrites are on contiguous pairs, and the normal form is unique, I think processing incrementally works if we can normalize the boundary region. The issue: after appending 'A', a W at the end of nf(P) can pair with it, then the resulting A can pair with the W before, etc. — but only within the last portion of the stack.

Let's think about what the stack looks like. Invariant to maintain: stack has no "WA" substring. When pushing 'A': the only new redex is at the top: (stack[-1]=='W', 'A'). Rewrite: pop W, push A, push C? That yields [.., A, C] where the A at position -2 could pair with a W at -3. So loop:

while stack and stack[-1]=='W'... no. Let's define carefully with the string form:

stack (list) representing current string, ending appropriately.
c = 'A': we have T = stack + "A". Find leftmost? Or any redex — for confluence any works, let's use rightmost to be simple:
while len(T)>=2 and T[-2]=='W' and T[-1]=='A': T[-2]='A'; T[-1]='C'. Then loop again: now T ends with 'C', so T[-2]='A', T[-1]='C' → condition fails. So the loop only runs once. Problem: the new A at T[-2] could pair with T[-3]=='W'. But the pair check requires adjacency: T[-3]='W', T[-2]='A' → that's a redex at positions (-3,-2). To handle: check pair (T[-3], T[-2]).

So a better loop: while len(T)>=2 and T[-2]=='W' and T[-1]=='A': do the rewrite. This only catches the topmost pair. After the rewrite, top is C. So we need a different representation: note that after the rewrite, the A that we created is at position -2 and it can cascade left. Let's model the cascade as: the A moves left, leaving C's behind.

Model: stack of "frozen" characters plus a moving A. Let's define state: stack S (no WA inside), and a flag: an A is currently "in flight" at the right end (not yet frozen). Actually simpler: think of the invariant that the frozen stack ends with... hmm.

Alternative model: Let's think about what the final result looks like structurally, by considering the "W" consumption. Let me think about the process differently: process from right to left!

Process from the right: the rightmost redex first. When processing right to left with a stack... For "WWA": rightmost redex at (1,2) → we'd build from the right: start with A at right end... but the A moves left so it interacts with the left part. Hmm, processing right to left: the A interacts with the W to its left, which is already processed. So process right-to-left with stack, where the stack contains the already-processed suffix, and we prepend? Prepending is awkward.

Let's think again with a cleaner insight.

Let's think about the transformation WA → AC as: A moves left by one, and the W becomes... Let's track: characters: positions i (W) and i+1 (A) → after: i: A, i+1: C. So the A moves left one step, and behind it a C appears? No — at position i we now have A (the moved A), and at i+1 we have C (the old A). So: A moves left one position, leaving a C at its old position. So the C's mark the path of A's.

So: each A moves left as long as there's a W immediately to its left. When it moves, it leaves a C behind. So an A stops when the character to its left is not W (or it reaches the start).

But multiple A's: A's move left; they can be blocked by other A's/C's. Also, when an A moves left past a W, that position now has A, so another A behind can't pass through (blocked by A). Hmm, but the C's — could a later A pass through a C? C blocks.

Wait, but this "A moves left through W's" — in "WWA", the A moves left one step: [W, A, C]... then it's at position 1 with a W at position 0 → moves again: [A, C, C]. So the A moved two steps. But earlier simulation confirmed "WWA" → "ACC". But for k=3 "WWWA": A moves: [W,W,A,C] → then A at position 2 with W at 1 → moves → [W,A,C,C] → A at position 1 with W at 0 → moves → [A,C,C,C]? But earlier simulation gave "WACC"! Contradiction. Let me recheck.

"WWWA": positions 0,1,2 = W, 3 = A. Redex at (2,3) → replace: position 2 becomes A, position 3 becomes C: [W,W,A,C]. Now redex at (1,2) → position 1 becomes A, position 2 becomes C: [W,A,C,C]. Redex at (0,1) → [A,C,C,C] = "ACCC".

But earlier I simulated "WWWA" as: replace WA at (2,3) → "WWAC"?? That's wrong: replacing positions 2,3 (A at index 3... wait "WWWA" = W(0) W(1) W(2) A(3). The WA substring is at indices 2,3. Replacing gives W(0) W(1) A(2) C(3) = "WWAC". Yes that matches [W,W,A,C]. Then I said "WA at positions 1,2 → replace → W A C C" = "WACC". Hmm: s = W W A C, indices 0..3. Redex at (1,2): W at 1, A at 2 → replace: position 1 = A, position 2 = C → result: s[0] + "AC" + s[3:] = "W" + "AC" + "C" = "WACC". Yes = [W,A,C,C]. Then redex at (0,1): W at 0, A at 1 → replace → "AC" + s[2:] = "AC" + "CC" = "ACCC" = [A,C,C,C]. 

Earlier I stopped at "WACC" thinking no redex, but there IS a redex at (0,1). Right. So k=3 → "ACCC".

So the pattern: k W's + A → A followed by (k+1) C's? k=1: "AC" ✓ (A + 1 C). k=2: "ACC" ✓. k=3: "ACCC" ✓. k=4: "ACCCC"? Let's verify k=4 via the moving model: each A moves left until blocked. With all W's, the A moves all the way to position 0, leaving C's: k W's → after moving k steps: position 0 = A, positions 1..k = C. So "A" + "C"*k. Length k+1 ✓.

Now consider "WAWA": A at 1: to its left is W(0) → moves to 0, leaving C at 1: [A, C, W, A]. Then A at 3: left is W(2) → moves to 2, leaving C at 3: [A,C,A,C]. Then A at 2: left is C → blocked. Result "ACAC" ✓ matches.

But careful about the moving model with multiple A's and blocking: does an A block another? Suppose "WWAA"? Let's simulate: S = W W A A. Redexes: (1,2). Leftmost → replace → W A C A. Redexes: (0,1). → A C C A. No more. Result "ACCA". Using moving model: A at 2 moves left through W(1) and W(0): leaves C's: [A, C, C, A] then the A at index 3: left is C → blocked. Result "ACCA" ✓.

Now "AWA": redex at (1,2) → A A C. Fine.

Now a case where an A blocks another A: "W A A" handled. What about an A moving left and then being blocked by another A that's in flight? Consider "WWA A"? handled. Consider "WAA": redex at (1,2) → W A C → redex at (0,1) → A C C. Moving model: A at 2 moves left through W's: to position 1 (blocked? A at position 1 exists). Hmm: "W A A": the A at index 2 wants to move left but index 1 has an A. In my model I'd process left-to-right: A at index 1 moves left through W(0) → [A, C, A], then A at index 2: left is C → blocked. Result "ACA"?? But actual is "ACC". ✗

Hmm. So the moving model with left-to-right processing gives "ACA" but correct is "ACC". Let's check "ACA" — does it contain WA? No, it's a normal form. But "ACC" is also normal. Contradiction with confluence?! Let me recheck "WAA" simulation.

S = "WAA". Redex "WA" at indices 0,1. Replace with "AC": result = "AC" + "A" = "ACA". Oh! I made an error. s[0:2] = "WA" → "AC", then s[2:] = "A" → "ACA". Yes "ACA" is correct. I previously wrote "W A C → A C C" wrongly. So "WAA" → "ACA". Moving model gives "ACA" ✓. 

So the moving model: each A (processed in some order) moves left through contiguous W's until blocked by a non-W (A, C, or start). Since the system is confluent (orthogonal), any order gives the same result. But which order is "valid"? The moving model as I described: process A's left to right; each moves left through W's. But careful: when A at position i moves left, it passes over W's and leaves C's. Does that affect a W that a later A would want? Later A's are to the right, and the moved A consumed W's to its left, which are further left, so they don't matter for later A's. Also, the C's left behind are at positions between, which block later A's — correct, since a C blocks (only W's are consumed).

Hmm wait, but is it true that A's only consume W's, and C's block? Let's verify with an example: "WW A A": done, "ACCA"? Let's re-simulate: S = "WWAA". Redex at (1,2) → W + "AC" + "A" = "WACA". Redex at (0,1) → "AC" + "CA" = "ACCA". ✓ Moving model: A at index 2 moves left through W(1), W(0) → leaves C at 2, C at 1, A at 0: [A,C,C,A]; then A at index 3: left is C → blocked → [A,C,C,A] = "ACCA" ✓.

Another: "WAWWA"? Simulate: S = W A W W A. Redex at (0,1) → "AC" + "WWA" = "ACWWA". Redex at (3,4) → "ACWW" + "AC" = "ACWWAC". Redex? "ACWWAC": A C W W A C — WA? positions (2,3)=W,W no; (3,4)=W,A yes → replace → "ACW" + "AC" + "AC" = "ACWACAC". Then WA? positions: A C W A C A C: (2,3)=W,A yes → "AC" + "AC" + "CAC" = "ACACCAC". WA? A C A C C A C — no. Result "ACACCAC".

Moving model: A at 1: moves left through W(0) → [A,C] then W W A at 2,3,4: A at 2? Let's index: process A's in order: original string W(0) A(1) W(2) W(3) A(4). A at 1: left neighbor W(0) → move to 0, leave C at 1: [A,C]. A at 4: left neighbor W(3) → move to 3, leave C at 4: [A,C,W,A,C]. A at 3 now (the moved one): left neighbor is C → blocked. Hmm, but in the moving model, after moving we should continue moving until blocked: A at 4 moves to 3, then checks left neighbor: W(2) → move to 2, leave C at 3: [A,C,A,C,C]; then left neighbor of position 2 is C(1) → blocked. Result: [A,C,A,C,C] = "ACACC". But simulation gave "ACACCAC" (7 chars). Length mismatch! Length is preserved: original length 5, result should be length 5. "ACACC" is length 5. Let me recheck the simulation.

S = "WAWWA" (5 chars). Redex at (0,1): "WA" → "AC": result = "AC" + "WWA" = "ACWWA" (5 chars). Redex: (3,4) = W,A → replace → "ACW" + "AC" + ... wait "ACWWA": indices 0=A,1=C,2=W,3=W,4=A. Redex at (3,4) → replace: position3=A, position4=C → "ACW"+"AC" = "ACWAC" (5 chars). Redex at (2,3) = W,A → replace → "AC" + "AC" + "C" = "ACACC". No WA. Result "ACACC" ✓ matches moving model. Good, my earlier simulation had errors.

So the moving model: For each 'A' in the original string, processed left to right, it moves left through the maximal run of W's immediately to its left (in the current configuration), stopping at the first non-W.

But careful: what if there are consecutive A's — e.g., "WA A": A at 1 moves to 0 leaving C at 1: [A,C,A]. Then A at 2: left neighbor is C → blocked. Final "ACA" ✓.

But what about the case where an A moves left and lands right after another A that later... no, A's never move right.

Hmm, but there's subtlety: what about an A whose left neighbor is an A that is itself moving? Since we process left to right, an A's left neighbors that are A's have already been resolved (frozen). Their positions: an A that has been resolved is now either at some position as A (frozen, not moving anymore) or... wait, when an A moves left, it freezes at its final position and leaves C's. Then the next A to the right processes. Its left neighbor could be: a C (frozen path of the previous A) → blocked; or a W (if the previous A didn't move and stayed put? no—) hmm.

Let me reconsider. Let's implement the model directly: 

Result computed as: we scan left to right maintaining output list. For character c:
- if c is not 'A': output.append(c); but if c == 'W', it stays.
- if c == 'A': it moves left through W's in the output. But the output's tail may be W's. Moving left through them: pop the W's, and each popped W becomes C, and the A ends at the position before the first non-W.

Implementation: if c == 'A': count k = number of trailing W's in output. Then remove those k W's, append k C's, then append 'A'? Wait: the A moves k positions left. The final configuration: positions [start .. start+k-1] were W's; after moving: start = A, start+1..start+k-1 = C? Let's see with k=2: "WW" + A → A moves 2 left: final: A at start, C at start+1, C at start+2? Original: W(start), W(start+1), A(start+2). Final: A(start), C(start+1), C(start+2). So we remove the 2 W's and append "A" then "C" then "C"? Hmm: remove k W's → output ends with something else; then append 'A' + 'C'*(k) → total length: (len - k) + 1 + k = len + 1? That's wrong; the A was one of the appended characters. Let's just say: the A is the appended char; the k W's become C's except the leftmost which becomes A... Actually: original chars: W×k then A. Result: A, C×k. So replace the last k+1 characters (k W's + A) with A + C×k. Wait but only if those k W's are contiguous and preceded by non-W... they are what they are (the A moves exactly k steps left where k = number of contiguous W's immediately to its left).

Hmm, but careful: after moving, the character to the left of the A is whatever was before the run of W's, which is a non-W (since we counted maximal run... well, the run of trailing W's in output is maximal by definition since we count all trailing W's). But actually is it maximal in the true current configuration? The output at this point represents the frozen state of the prefix, and the A in flight... In the model, we treat output as fully frozen prefix. The A moves left through the trailing W's of the frozen prefix. Since the frozen prefix is a normal form (no WA), the char before the trailing W run is not W (unless output is all W's). Good.

So algorithm:
out = []  # list
for c in S:
  if c == 'W': out.append('W')
  else:  # 'A' or other letters
    if c == 'A':
      k = 0
      while out and out[-1] == 'W': out.pop(); k += 1
      out.append('A')
      out.extend(['C']*k)
    else:
      out.append(c)

Wait, but the popped W's — the leftmost popped W becomes A and the rest become C's. Since we pop all k W's and then append A + C*k, order: A, then C's. ✓ matches: W×k + A → A + C×k.

Hmm, but is the number of steps right? The A moves left k steps where k = number of W's to its left. But could the A be blocked by something and then... no. Also could an A move left through W's and the resulting configuration allow further movement? After moving k steps, the char to the left is non-W or start → stopped.

But wait — one more consideration: does the movement of an A affect other A's to its right in a way that's not captured? The C's left behind block. Yes captured.

But hmm, another subtlety: does an A moving left "consume" W's that a later A would have used? No, the consumed W's are to the left of the earlier A, hence not accessible to later A's anyway.

Also: could the movement of a later A be affected by an earlier A's movement in a positive way (creating W's)? No, W's are never created.

So the algorithm is O(n) amortized? The while loop pops W's; total pops across all is ≤ n. Fine.

Let's test on samples:
Sample 1: "WACWA": 
- W → out=[W]
- A: trailing W's: k=1 → pop W, out=[], append A → [A], append C → [A,C].
- C → [A,C,C]
- W → [A,C,C,W]
- A: trailing W's k=1 → pop → [A,C,C], append A, C → [A,C,C,A,C] = "ACCAC" ✓ matches expected.

Sample 2: "WWA": W,W → [W,W]; A: k=2 → pop both → [], append A, C, C → "ACC" ✓.

Sample 3: "WWWWW" → "WWWWW" ✓.

Great.

Edge: what about 'A' at start with no W: k=0 → append A ✓.

Let me also double check the model against a brute force mentally on a trickier example: "WA WA"... "WAWA" done ✓ ("ACAC").

"WAAW": simulate: W A A W → redex (0,1) → A C A W → redex (2,3) → A C A C = "ACAC". Moving model: W→[W]; A: k=1 → [A,C]; A: trailing char C, k=0 → [A,C,A]; W → [A,C,A,W]. Result "ACAW" ✗! Hmm. Expected "ACAC".

Wait, my model output for "WAAW": [A,C,A,W] = "ACAW" which contains WA at (2,3). Bug! Because I process left to right and the last A comes before the W. Right — the model processes A's left to right, but the A at index 2 in "WAAW" has left neighbor A at index 1 (frozen as C) → blocked. But the actual rewriting: after A(1) moves to 0 leaving C at 1, we have [A, C, A, W] and then the redex (2,3) applies. So the model needs to handle A's that are to the right moving right? No — the redex at (2,3) means the A at index 3 moves left to 2. But in left-to-right processing, I hadn't reached index 3 yet.

Hmm right, so the model isn't just "each A moves left". The redexes can involve an A moving left into a position occupied by a character to the... wait no. Let me redo: "W A A W": indices 0=W,1=A,2=A,3=W. Redex "WA" at (0,1) → replace → [A,C,A,W]. Redex "WA" at (2,3) → replace → [A,C,A,C]. So the final result "ACAC". In moving-model terms: A at 1 moved left to 0. A at 2 stayed. W at 3 became... it became C, paired with A at 2 which moved right?! No — the redex (2,3) = (A, W)?? No! The redex is "WA": W then A. In [A,C,A,W], positions 2,3 are A,W — that's "AW", not "WA". So there's no redex there! Let me recheck: "ACAW" = A C A W. Is there "WA"? positions: (0,1)=AC no, (1,2)=CA no, (2,3)=AW no. So no redex, and "ACAW" is the normal form. I made an error.

So "WAAW" → "ACAW". Fine, model ✓.

Let me test more: "WAWWA" gave "ACACC" both ways ✓.

Another test: "AWAWA": simulate: redex (1,2) → A A C W A → redex (3,4) → A A C A C. Normal? "AACAC": no WA ✓. Moving model: A→[A]; W→[A,W]; A: k=1 → pop W → [A], append A, C → [A,A,C]; W → [A,A,C,W]; A: k=1 → pop W → [A,A,C], append A,C → [A,A,C,A,C] = "AACAC" ✓.

Great, the model works. Let me also consider potential issue: the A moves left through W's; but what if the W's to its left in the frozen prefix are separated by... no, they're contiguous trailing W's.

One more consideration: is the frozen prefix always the correct normal form and does the A only interact with trailing W's? Suppose prefix frozen = "ACW" and next char 'A': A moves left through W → "ACA" + "C" = "ACAC". Simulate "WCWA"? hmm that's W C W A → redex (2,3) → W C A C → redex (1,2) → W A C C → redex (0,1) → A C C C = "ACCC". Moving model: W → [W]; C → [W,C]; W → [W,C,W]; A: k=1 → pop W → [W,C], append A,C → [W,C,A,C] = "WCAC". Hmm ✗! Expected "ACCC" but model gives "WCAC".

Hmm! The A moved left one step and stopped because the char before was C. But in the true simulation, after the A moves left, a new A appears at the old W position... wait. Let's redo: "WCWA": W(0) C(1) W(2) A(3). Redex (2,3): replace → W C A C. Now redex at (1,2)? positions 1,2 = C,A → no. Positions 0,1 = W,C → no. So "WCAC" is normal! My simulation above was wrong (I wrongly wrote redex at (1,2) as CA... I wrote "W C A C → redex (1,2) → W A C C" — positions 1,2 in "WCAC" are C and A — "CA" not "WA". So no redex.) Good: "WCAC" ✓ matches model.

OK so the model seems right. Let me now think about whether the model handles the interaction where an A moving left is blocked by a C, but the C was created by an earlier A's movement... yes, blocked correctly.

Hmm, but wait. Let me reconsider the earlier "WWWA" case with the model: W,W,W → [W,W,W]; A: k=3 → pop all → [], append A,C,C,C → "ACCC" ✓ matches corrected simulation.

Now let's double-check with brute force reasoning on a slightly complex case: "WAWWA" done. "WWAWA": 
Model: W,W → [W,W]; A: k=2 → pop → [], A,C,C → [A,C,C]; W → [A,C,C,W]; A: k=1 → [A,C,C,A,C] = "ACCAC".
Brute: "WWAWA" → redex (1,2) → W A C W A → redex (0,1) → A C C W A → redex (3,4) → A C C A C = "ACCAC" ✓.

Great.

Now, let me write the code with an efficient approach using lists, or better: track trailing W count.

Efficient implementation: maintain out as a list of chars, plus we need to pop trailing W's — that's fine with a list; total pops bounded by number of W's.

But there's an optimization: we could avoid materializing... n=3e5, trivial. Just use a list.

Code:

import sys
def main():
    s = sys.stdin.readline().strip()
    out = []
    ap = out.append
    for c in s:
        if c != 'A':
            ap(c)
        else:
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            ap('A')
            if k:
                out.extend('C'*k)
    sys.stdout.write(''.join(out) + '\n')

Wait — careful: `out.extend('C'*k)` creates a string of length k; total fine.

Hmm, but wait: is popping trailing W's and then appending 'A' + 'C'*k correct in terms of positions? The k W's occupied the last k positions; after the A moves k steps left, those k positions become: leftmost of them (which was the first W of the run) becomes A, and the remaining k-1 become C, plus the A's original position becomes C. So total: A followed by C×k. ✓ (positions: run start → A, run start+1..run start+k-1 → C, and the A's own position → C: that's C×(k-1) + C = C×k ✓).

Now, is the left-to-right processing order of the A's valid (confluence ensures any order gives the same normal form, and our process is a valid rewriting sequence)? Each step we apply: A at position p with W's at p-1...p-k → we produce A at p-k and C's. This corresponds to k applications of the rule (each moving A one step left). Valid ✓. And the final result has no WA (invariant maintained: out never contains WA — check: appending non-A char: 'W' after anything: creates WA? needs A after W — no. Other chars: no. Appending 'A' preceded by non-W: no new WA. And the 'C's appended: 'C' then... no. Actually after appending A and C's, could there be a WA formed? The last char is C (if k>0) or A preceded by non-W. Fine.) ✓ So the result is a normal form, and by confluence it's THE answer.

Let me also handle input reading robustly: read all of stdin, strip whitespace.

Final code:

import sys
def main():
    data = sys.stdin.read().split()
    if not data: print(); return
    s = data[0]
    ...

Let me write it.

I'll also consider using an array-based approach for speed, but list is fine for 3e5.

Done.
</thinking>

## Analysis

The key observation: the rule `WA → AC` means **an 'A' moves one step to the left, leaving a 'C' behind it**. It stops when the character to its left is not a 'W'.

Since the left-hand side `WA` never overlaps itself, this rewriting system has no critical pairs (it's orthogonal) and is terminating — hence **confluent**: any reduction order yields the same normal form.

So I process the string left to right, keeping a "frozen" prefix in a list:
- If the character is not `A`, just push it.
- If it is `A`: count `k` = number of trailing `W`s in the frozen prefix. The `A` walks `k` steps left, so those `k+1` characters (`W`×k + `A`) become `A` followed by `C`×k.

The frozen prefix never contains `WA`, so the result is a normal form, and by confluence it's *the* answer.

**Verification with samples:**
- `WACWA`: `[W]` → A pops 1 W → `[A,C]` → `C` → `W` → A pops W → `ACCAC` ✓
- `WWA`: `[W,W]` → A pops 2 W's → `ACC` ✓
- `WWWWW`: no A's → `WWWWW` ✓

Extra checks done by hand: `WWWA → ACCC` ✓, `WAWWA → ACACC` ✓, `WAAW → ACAW` ✓ (normal form), `WCWA → WCAC` ✓.

Total pops across the whole run are bounded by the number of `W`s, so the algorithm is O(n).

```python
import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        sys.stdout.write('\n')
        return
    s = data[0]

    out = []
    ap = out.append
    for c in s:
        if c != 'A':
            ap(c)
        else:
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            ap('A')
            if k:
                out.extend('C' * k)

    sys.stdout.write(''.join(out) + '\n')

main()
```