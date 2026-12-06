import sys
from bisect import bisect_right
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    A = data[2:2 + n]
    B = data[2 + n:2 + n + m]

    pos = defaultdict(list)
    for i, a in enumerate(A):
        pos[a].append(i)  # positions are increasing by construction

    # Greedy leftmost embedding of B in A
    I = []  # I[k] = greedy position of B[k] (0-indexed)
    cur = -1
    for b in B:
        lst = pos.get(b)
        if lst is None:
            print("No")
            return
        j = bisect_right(lst, cur)
        if j == len(lst):
            print("No")
            return
        cur = lst[j]
        I.append(cur)

    # There are >= 2 embeddings iff for some k there is another occurrence
    # of B[k] strictly between I[k] and I[k+1] (I[M] bounded by N-1, i.e. <= n-1).
    for k in range(m):
        lst = pos[B[k]]
        lo = bisect_right(lst, I[k])          # first index with position > I[k]
        hi_bound = I[k + 1] if k + 1 < m else n  # exclusive upper bound (positions < hi_bound)
        if lo < bisect_right(lst, hi_bound - 1):
            print("Yes")
            return
    print("No")

main()