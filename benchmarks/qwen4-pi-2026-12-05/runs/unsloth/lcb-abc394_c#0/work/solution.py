import sys

def main():
    s = sys.stdin.readline().strip()
    stack = []
    for ch in s:
        if ch == 'A':
            count = 0
            while stack and stack[-1] == 'W':
                stack.pop()
                count += 1
            stack.append('A')
            stack.extend('C' * count)
        else:
            stack.append(ch)
    sys.stdout.write(''.join(stack) + '\n')

main()