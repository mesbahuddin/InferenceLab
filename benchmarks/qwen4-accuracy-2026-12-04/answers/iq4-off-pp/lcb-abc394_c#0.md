Looking at this problem, I need to repeatedly replace the leftmost "WA" with "AC" until no "WA" exists. A stack-based approach efficiently handles this: I process characters one by one, and whenever I encounter 'A' with 'W' on top of the stack, I pop the 'W', push 'A', then push 'C'. This naturally finds and replaces the leftmost occurrence each time.

```python
S = input()
stack = []
for c in S:
    if c == 'A' and stack and stack[-1] == 'W':
        stack.pop()
        stack.append('A')
        stack.append('C')
    else:
        stack.append(c)
print(''.join(stack))
```