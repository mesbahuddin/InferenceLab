import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1])
    A = list(map(int, data[2:2+N]))
    B = list(map(int, data[2+N:2+N+M]))

    # positions of each value in A (1-indexed)
    pos = {}
    for i, a in enumerate(A, 1):
        pos.setdefault(a, []).append(i)

    # L[k] = end position of greedy leftmost match of B[1..k] (L[0] = 0)
    L = [0] * (M + 1)
    cur = 0
    for k in range(1, M + 1):
        plist = pos.get(B[k-1])
        if plist is None:
            print("No")
            return
        idx = bisect_right(plist, cur)
        if idx == len(plist):
            print("No")
            return
        cur = plist[idx]
        L[k] = cur
    # At least one subsequence equal to B exists (the greedy leftmost one).
    # Answer is Yes iff some other matching exists: this happens iff for some k,
    # the first occurrence q of B[k] after L[k] still allows B[k+1..M] to match
    # in A[q..N], i.e. R[q] <= k+1 where R[i] = smallest j with B[j..M] a
    # subsequence of A[i..N].
    # R via right-to-left greedy: R[i] = smallest j with B[j..M] a subsequence of A[i..N].
    R = [M + 2] * (N + 2)
    p = M
    for i in range(N, 0, -1):
        if p >= 1 and A[i-1] == B[p-1]:
            p -= 1
        R[i] = p + 1
    R[N + 1] = M + 1

    for j in range(1, M + 1):
        plist = pos[B[j-1]]
        idx = bisect_right(plist, L[j])
        if idx < len(plist):
            q = plist[idx]
            if R[q + 1] <= j + 1:
                print("Yes")
                return
    print("No")

main()