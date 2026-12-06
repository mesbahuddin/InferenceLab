import sys

def main():
    s = sys.stdin.readline().strip()
    stack = []
    for c in s:
        if c == 'A' and stack and stack[-1] == 'W':
            # Cascade: pop all trailing 'W's; each WA -> AC merge.
            # k trailing W's + A becomes 'A' followed by k 'C's.
            k = 0
            while stack and stack[-1] == 'W':
                stack.pop()
                k += 1
            stack.append('A')
            stack.extend(['C'] * k)
        else:
            stack.append(c)
    sys.stdout.write(''.join(stack))

main()