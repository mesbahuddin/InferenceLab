import sys

def main():
    s = sys.stdin.readline().strip()
    stack = []
    for c in s:
        stack.append(c)
        # Fix occurrences of "WA" near the end of the stack (leftmost-first
        # order is preserved since all earlier occurrences were already fixed).
        while True:
            n = len(stack)
            if n >= 2 and stack[-2] == 'W' and stack[-1] == 'A':
                stack[-2] = 'A'
                stack[-1] = 'C'
            elif n >= 3 and stack[-3] == 'W' and stack[-2] == 'A' and stack[-1] == 'C':
                stack[-3] = 'A'
                stack[-2] = 'C'
            else:
                break
    sys.stdout.write(''.join(stack) + '\n')

main()