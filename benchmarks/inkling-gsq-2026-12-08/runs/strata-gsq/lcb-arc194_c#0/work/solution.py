import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    A = [int(next(it)) for _ in range(n)]
    B = [int(next(it)) for _ in range(n)]
    C = [int(next(it)) for _ in range(n)]

    P = []  # indices where A=0, B=1 (need flip 0->1)
    Q = []  # indices where A=1, B=0 (need flip 1->0)
    fixed_sum = 0  # sum of C over indices where A==B and A==1
    for i in range(n):
        if A[i] == B[i]:
            if A[i] == 1:
                fixed_sum += C[i]
        elif A[i] == 0:
            P.append(C[i])
        else:
            Q.append(C[i])

    p, q = len(P), len(Q)
    M = p + q

    total = M * fixed_sum

    # All Q flips happen first (slots 1..q), then all P flips (slots q+1..M).
    # Within Q: largest C -> earliest slot (minimizes sum C*slot).
    Q.sort(reverse=True)
    for r, c in enumerate(Q):
        slot = r + 1
        total += c * (slot - 1)

    # Within P: largest C -> latest slot (maximizes sum C*slot, i.e., minimizes sum C*(M+1-slot)).
    P.sort(reverse=True)
    for r, c in enumerate(P):
        slot = M - r
        total += c * (M + 1 - slot)

    print(total)

if __name__ == "__main__":
    main()
