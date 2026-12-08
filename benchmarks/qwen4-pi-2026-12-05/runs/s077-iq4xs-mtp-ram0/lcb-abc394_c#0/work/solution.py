import sys

def main():
    s = list(sys.stdin.readline().strip())
    n = len(s)
    i = 0
    while i + 1 < n:
        if s[i] == 'W' and s[i + 1] == 'A':
            s[i] = 'A'
            s[i + 1] = 'C'
            j = i - 1
            while j >= 0 and s[j] == 'W':
                s[j] = 'A'
                s[j + 1] = 'C'
                j -= 1
            i += 2
        else:
            i += 1
    sys.stdout.write(''.join(s) + '\n')

main()
