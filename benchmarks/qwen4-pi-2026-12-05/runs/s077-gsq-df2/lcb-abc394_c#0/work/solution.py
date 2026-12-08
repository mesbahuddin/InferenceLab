import sys

def main():
    s = sys.stdin.readline().strip()
    out = []
    for c in s:
        if c == 'A':
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            out.append('A')
            out.append('C' * k)
        else:
            out.append(c)
    sys.stdout.write(''.join(out) + '\n')

main()