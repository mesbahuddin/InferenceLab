import sys

def main():
    s = sys.stdin.readline().strip()
    out = []
    k = 0  # number of consecutive W's seen so far
    for ch in s:
        if ch == 'W':
            k += 1
        elif ch == 'A':
            out.append('A')
            if k:
                out.append('C' * k)
                k = 0
        else:
            if k:
                out.append('W' * k)
                k = 0
            out.append(ch)
    if k:
        out.append('W' * k)
    sys.stdout.write(''.join(out) + '\n')

main()