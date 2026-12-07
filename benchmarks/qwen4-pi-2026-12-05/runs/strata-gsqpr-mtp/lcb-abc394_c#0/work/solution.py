import sys


def main():
    data = sys.stdin.read().strip()
    stack = []
    append = stack.append
    extend = stack.extend
    for c in data:
        if c == 'W':
            append('W')
        elif c == 'A':
            # Pop trailing W's; they get absorbed: W^k A -> A C^k
            k = 0
            while stack and stack[-1] == 'W':
                stack.pop()
                k += 1
            append('A')
            if k:
                extend('C' * k)
        else:
            append(c)
    sys.stdout.write(''.join(stack))


if __name__ == '__main__':
    main()