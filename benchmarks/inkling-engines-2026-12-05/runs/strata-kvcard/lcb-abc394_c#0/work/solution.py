import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    s = data[0]
    stack = []
    for ch in s:
        if ch == 'W':
            stack.append('W')
        elif ch == 'A':
            stack.append('A')
            m = len(stack) - 1
            while m >= 1 and stack[m - 1] == 'W' and stack[m] == 'A':
                stack[m - 1] = 'A'
                stack[m] = 'C'
                m -= 1
        else:
            stack.append(ch)
    sys.stdout.write(''.join(stack))

if __name__ == '__main__':
    main()
