import sys
from bisect import bisect_left, bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))

    pos = {}
    for i, v in enumerate(A):
        pos.setdefault(v, []).append(i)

    # Greedy leftmost match
    forward = []
    cur = 0
    ok = True
    for v in B:
        lst = pos.get(v)
        if not lst:
            ok = False
            break
        k = bisect_left(lst, cur)
        if k == len(lst):
            ok = False
            break
        cur = lst[k] + 1
        forward.append(cur - 1)
    if not ok:
        print("No")
        return

    # Greedy rightmost match
    backward = []
    cur = n - 1
    for v in reversed(B):
        lst = pos.get(v)
        # rightmost occurrence <= cur
        k = bisect_right(lst, cur)
        if k == 0:
            break
        backward.append(lst[k-1])
        cur = lst[k-1] - 1
    else:
        backward.reverse()
        print("Yes" if backward != forward else "No")
        return
    print("No")

main()