import sys

def main():
    s = sys.stdin.readline().strip()
    out = []
    for c in s:
        if c == 'A':
            # Each 'W' on top of the stack, together with this 'A', forms a WA
            # occurrence that becomes AC. Chained W's cascade: A followed by k C's.
            k = 0
            while out and out[-1] == 'W':
                out.pop()
                k += 1
            if k:
                out.append('A')
                out.extend(['C'] * k)
            else:
                out.append('A')
        else:
            out.append(c)
    sys.stdout.write(''.join(out) + '\n')

main()