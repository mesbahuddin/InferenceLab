import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    n = int(data[p]); p += 1
    contests = []
    for _ in range(n):
        l = int(data[p]); r = int(data[p+1]); p += 2
        contests.append((l, r))
    q = int(data[p]); p += 1
    out = []
    for _ in range(q):
        x = int(data[p]); p += 1
        r = x
        for l, rr in contests:
            if l <= r <= rr:
                r += 1
        out.append(r)
    sys.stdout.write('\n'.join(map(str, out)) + '\n')

if __name__ == '__main__':
    main()