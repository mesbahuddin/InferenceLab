import sys


def main():
    s = sys.stdin.readline().strip()
    stack = []
    for c in s:
        stack.append(c)
        # The only new redex possible after appending one char is the topmost
        # pair; reducing there can only create a new redex just to its left.
        pos = len(stack) - 2
        while pos >= 0 and stack[pos] == 'W' and stack[pos + 1] == 'A':
            stack[pos] = 'A'
            stack[pos + 1] = 'C'
            pos -= 1
    sys.stdout.write(''.join(stack))


if __name__ == '__main__':
    main()
