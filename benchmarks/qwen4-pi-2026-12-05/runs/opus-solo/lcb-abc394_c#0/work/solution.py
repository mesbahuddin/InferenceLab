import sys


def main():
    s = list(sys.stdin.readline().strip())
    for i in range(len(s) - 2, -1, -1):
        if s[i] == 'W' and s[i + 1] == 'A':
            s[i] = 'A'
            s[i + 1] = 'C'
    sys.stdout.write(''.join(s) + '\n')


main()
