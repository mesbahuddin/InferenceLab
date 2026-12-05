import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    A = data[2:2 + n]
    B = data[2 + n:2 + n + m]

    # positions of each value in A (keep values as raw bytes for comparison)
    pos = {}
    for i, v in enumerate(A):
        if v in pos:
            pos[v].append(i)
        else:
            pos[v] = [i]

    # greedy earliest match of B in A (forward)
    p = []  # p[k] = earliest possible position of B[k]
    cur = -1
    for k in range(m):
        lst = pos.get(B[k])
        if not lst:
            print("No")
            return
        i = bisect_right(lst, cur)
        if i == len(lst):
            print("No")
            return
        cur = lst[i]
        p.append(cur)

    # greedy latest match from the right: L[k] = latest position such that
    # B[k..m-1] can be matched within A[L[k]..]
    L = [n] * (m + 1)  # L[m] = +inf sentinel
    ok = True
    for k in range(m - 1, -1, -1):
        lst = pos.get(B[k])
        # need position < L[k+1]
        i = bisect_left(lst, L[k + 1]) - 1
        if i < 0:
            ok = False
            break
        L[k] = lst[i]
    if not ok:
        print("No")
        return

    # There is at least one matching subsequence (p). Count >= 2 iff for some
    # k there is an alternative position q for B[k] with p[k-1] < q <= L[k+1]
    # (and q != p[k]).
    for k in range(m):
        lst = pos[B[k]]
        left = p[k - 1] if k > 0 else -1
        lo = bisect_right(lst, left)
        hi = bisect_left(lst, L[k + 1])
        if hi - lo >= 2:
            print("Yes")
            return
    print("No")

main()