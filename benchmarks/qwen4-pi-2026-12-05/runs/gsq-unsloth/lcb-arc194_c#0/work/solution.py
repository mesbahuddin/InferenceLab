import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    A = data[idx:idx + n]; idx += n
    B = data[idx:idx + n]; idx += n
    C = data[idx:idx + n]; idx += n

    # initial weight
    W = 0
    P = []  # A=1 -> flip to 0 (delta = -C), want large C first
    Q = []  # A=0 -> flip to 1 (delta = +C), want small C first
    for i in range(n):
        a = A[i]
        b = B[i]
        c = int(C[i])
        if a == b'1':
            W += c
            if b == b'0':
                P.append(c)
        else:
            if b == b'1':
                Q.append(c)

    # P sorted by C descending, Q sorted by C ascending
    P.sort(reverse=True)
    Q.sort()

    total = 0
    for c in P:
        W -= c
        total += W
    for c in Q:
        W += c
        total += W

    sys.stdout.write(str(total) + "\n")

main()