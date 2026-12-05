Looking at this problem, I need to repeatedly replace the leftmost "WA" with "AC" until no "WA" substring exists.

**Key Insight:** Using a stack-based approach, I can process characters left to right efficiently. When I encounter 'A' and the top of the stack is 'W', I replace them with "AC". This naturally handles the leftmost-first requirement because:
- Processing left to right means earlier "WA" pairs are handled first
- After a replacement, the new characters might form a new "WA" with what's before them (e.g., "WWA" → stack has W,W then A triggers replacement → W,AC → but now the remaining W is before AC... wait, the stack already committed the first W)

Actually, let me reconsider. With a stack:
- "WWA": Push W → stack=[W]. Push W → stack=[W,W]. Push A → top is W, so pop and push A,C → stack=[W,A,C]. Now top is C, not W, so done. Result: "WAC"... but expected is "ACC".

Hmm, this doesn't work for all cases. But wait - after getting "WAC", there's still a "WA" at positions 1-2. I need to process further.

Let me re-examine: After stack=[W,A,C], the result so far is "WAC" which still has "WA". I need another pass, or a smarter approach.

Actually, the stack approach *does* work if I handle it correctly: when I push 'A' and see 'W' on top, I replace with "AC". But then the 'A' in "AC" could combine with a 'W' below it. Let me trace again:

"WWA": Push W → [W]. Push W → [W,W]. Push A → top is W, replace: [W] + [A,C] = [W,A,C]. Now check: is there still a WA? Yes, positions 0-1. 

The issue is that after replacement, I should check if the newly placed 'A' can combine with the element below it. But in the stack, after placing A at position 1, position 0 is W - forming "WA" again.

**Better approach:** Use a stack and process greedily. After pushing "AC", check if the 'A' can merge with what's below:

```python
S = input()
stack = []
for c in S:
    if c == 'A' and stack and stack[-1] == 'W':
        stack.pop()
        stack.append('A')
        stack.append('C')
        # Now check if new 'A' can combine with element below
        # But 'A' can't form WA with anything below (WA needs W then A)
        # However, we need to check if the char below the new 'A' is 'W'
        # Actually, after popping W and adding A,C, we should check if
        # the element before 'A' is 'W' - if so, that WA needs processing too
        # But we process left-to-right, so earlier WAs are already handled
    else:
        stack.append(c)
```

Wait - the leftmost-first rule means earlier WAs get processed first. Since we go left to right, when we see 'A' after 'W', that IS the leftmost occurrence. After replacing, any new "WA" formed would involve characters we already processed. Let me trace "WWA" more carefully:

Process W(0): stack=[W]. Process W(1): stack=[W,W]. Process A(2): top is W → pop, push A,C → stack=[W,A,C]. Result "WAC". But "WAC" still has WA at 0-1!

The problem is that after replacement, we might create a new WA with previously-processed characters. But the leftmost WA (0-1) was there BEFORE we processed position 2. The issue is we should have processed it first.

Actually, re-reading the problem: we always replace the **leftmost** WA. In "WWA", the leftmost WA is at position 1-2 (0-indexed). After replacing: "WAC". Now leftmost WA is at 0-1. Replace: "ACC". 

With my stack approach, when I process A(2), I see W(1) on top and replace. But I miss that W(0) now forms WA with... no, W(0) and A(1) in "WAC" - but A is at index 1 now. The stack is [W, A, C]. The WA at indices 0-1 hasn't been caught.

**Fix:** After the replacement, keep checking if the new 'A' forms WA with the element below:

```python
S = input().strip()
stack = []
for c in S:
    stack.append(c)
    while len(stack) >= 2 and stack[-2] == 'W' and stack[-1] == 'A':
        stack[-2] = 'A'
        stack[-1] = 'C'
print(''.join(stack))
```

Trace "WWA": Push W → [W]. Push W → [W,W]. Push A → [W,W,A]. Check: stack[-2]=W, stack[-1]=A → replace: [W,A,C]. Check again: stack[-2]=W, stack[-1]=A → replace: [A,C,C]. Check: len=2, stack[-2]=A, not W → done. Result: "ACC" ✓

Trace "WACWA": Push W→[W]. Push A→[W,A]. Check: W,A → [A,C]. Push C→[A,C]. Push W→[A,C,W]. Push A→[A,C,W,A]. Check: W,A → [A,C,A,C]. Check: stack[-2]=C, not W → done. Result: "ACCAC" ✓

```python
S = input().strip()
stack = []
for c in S:
    stack.append(c)
    while len(stack) >= 2 and stack[-2] == 'W' and stack[-1] == 'A':
        stack[-2] = 'A'
        stack[-1] = 'C'
print(''.join(stack))
```