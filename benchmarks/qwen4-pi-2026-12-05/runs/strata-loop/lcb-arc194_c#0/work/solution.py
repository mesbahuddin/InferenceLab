import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    n = int(data[idx]); idx += 1
    A = data[idx:idx+n]; idx += n
    B = data[idx:idx+n]; idx += n
    C = data[idx:idx+n]; idx += n
    # Convert to ints
    A = [int(x) for x in A]
    B = [int(x) for x in B]
    C = [int(x) for x in C]

    # Classify indices
    # D1: A=1,B=0 (must flip off)
    # D0: A=0,B=1 (must flip on)
    # K : A=1,B=1 (common ones; may be "excursed" via an off/on round trip)
    D1 = [(C[i], i) for i in range(n) if A[i] == 1 and B[i] == 0]
    D0 = [(C[i], i) for i in range(n) if A[i] == 0 and B[i] == 1]
    K  = [(C[i], i) for i in range(n) if A[i] == 1 and B[i] == 1]
    p, q, k = len(D1), len(D0), len(K)

    D1.sort()              # ascending by key (C, i)
    D0.sort()
    K.sort(reverse=True)   # descending by key

    preD1 = [0]*(p+1)
    for i, (c, _) in enumerate(D1):
        preD1[i+1] = preD1[i] + c
    preD0 = [0]*(q+1)
    for i, (c, _) in enumerate(D0):
        preD0[i+1] = preD0[i] + c
    W_K = 0
    for c, _ in K:
        W_K += c

    # Baseline cost with S = empty set (no excursions)
    # offs = D1 in descending key order; ons = D0 in ascending key order.
    # For D1 element at 0-indexed position pi in descending order, n = pi.
    # For D0 element at 1-indexed position j (ascending), n = q - j + 1.
    # All common ones stay on for all m = p+q operations.
    CA = 0
    for pi, (c, _) in enumerate(reversed(D1)):
        CA += c * pi
    CB = 0
    for j, (c, _) in enumerate(D0, 1):
        CB += c * (q - j + 1)
    cur_total = CA + CB + W_K * (p + q)
    best = cur_total

    W_S = 0  # sum of C over current excursion set S
    for r in range(1, k+1):
        cj, ij = K[r-1]
        keyj = (cj, ij)
        cntD1_gt = p - bisect_right(D1, keyj)
        pos = bisect_left(D1, keyj)
        sumD1_lt = preD1[pos]
        cntD0_lt = bisect_left(D0, keyj)
        sumD0_lt = preD0[cntD0_lt]
        delta = sumD1_lt + sumD0_lt + cj * (cntD1_gt - cntD0_lt - p + 1) + 2 * (W_K - W_S - cj)
        cur_total += delta
        if cur_total < best:
            best = cur_total
        W_S += cj

    sys.stdout.write(str(best) + "\n")

if __name__ == "__main__":
    main()