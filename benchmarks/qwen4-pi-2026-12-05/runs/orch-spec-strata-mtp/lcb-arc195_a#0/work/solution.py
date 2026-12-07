import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1])
    A = data[2:2+N]
    B = data[2+N:2+N+M]

    # positions of each value in A (1-indexed), sorted
    pos = {}
    for i, v in enumerate(A, 1):
        if v in pos:
            pos[v].append(i)
        else:
            pos[v] = [i]

    # E[j] = earliest end position of a match of B[1..j]; E[0] = 0
    E = [0] * (M + 1)
    for j in range(1, M + 1):
        lst = pos.get(B[j-1])
        if not lst:
            print("No")
            return
        k = bisect_left(lst, E[j-1] + 1)
        if k == len(lst):
            print("No")
            return
        E[j] = lst[k]

    # L[j] = latest start position of a match of B[j..M] (1-indexed); L[M+1] = N+1
    L = [0] * (M + 2)
    L[M+1] = N + 1
    ok = True
    for j in range(M, 0, -1):
        lst = pos.get(B[j-1])
        if not lst:
            ok = False
            break
        # largest occurrence <= L[j+1] - 1
        k = bisect_right(lst, L[j+1] - 1)
        if k == 0:
            ok = False
            break
        L[j] = lst[k-1]
    if not ok:
        print("No")
        return

    # Two matches exist iff for some j there are >=2 occurrences of B[j]
    # strictly inside (E[j-1], L[j+1]-1]
    for j in range(1, M + 1):
        lo = E[j-1]
        hi = L[j+1] - 1
        lst = pos[B[j-1]]
        a = bisect_right(lst, lo)
        b = bisect_left(lst, hi + 1)
        if b - a >= 2:
            print("Yes")
            return
    print("No")

main()