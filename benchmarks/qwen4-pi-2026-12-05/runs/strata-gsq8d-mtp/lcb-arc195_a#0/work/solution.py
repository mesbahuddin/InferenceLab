import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1])
    A = data[2:2 + N]
    B = data[2 + N:2 + N + M]

    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i + 1)  # 1-indexed positions

    # pre[j]: minimal end position of a match of B[1..j] (0 = empty prefix)
    pre = [0] * (M + 1)
    for j in range(1, M + 1):
        lst = pos.get(B[j - 1])
        if not lst:
            print("No")
            return
        idx = bisect_right(lst, pre[j - 1])
        if idx == len(lst):
            print("No")
            return
        pre[j] = lst[idx]

    # suf[j]: maximal start position of a match of B[j..M] (N+1 = empty suffix)
    suf = [N + 1] * (M + 2)
    for j in range(M, 0, -1):
        lst = pos.get(B[j - 1])
        if not lst:
            print("No")
            return
        idx = bisect_left(lst, suf[j + 1]) - 1
        if idx < 0:
            print("No")
            return
        suf[j] = lst[idx]

    # B is matchable (pre[M] exists). Count >= 2 iff some j has >= 2 usable positions.
    for j in range(1, M + 1):
        lst = pos[B[j - 1]]
        lo = bisect_right(lst, pre[j - 1])       # first p > pre[j-1]
        hi = bisect_left(lst, suf[j + 1])        # first p >= suf[j+1]
        if hi - lo >= 2:
            print("Yes")
            return
    print("No")

main()