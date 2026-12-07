import sys

def main():
    s = sys.stdin.readline().strip()
    n = len(s)
    out = []
    i = 0
    while i < n:
        if s[i] == 'W':
            j = i
            while j < n and s[j] == 'W':
                j += 1
            if j < n and s[j] == 'A':
                # run of (j-i) W's followed by an A: the whole run converts
                out.append('A')
                out.append('C' * (j - i))
                i = j + 1
            else:
                out.append(s[i:j])
                i = j
        else:
            out.append(s[i])
            i += 1
    sys.stdout.write(''.join(out) + '\n')

main()