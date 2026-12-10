import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    A = [int(next(it)) for _ in range(n)]
    B = [int(next(it)) for _ in range(m)]

    # Leftmost subsequence positions (greedy earliest)
    p = []
    j = 0
    for i in range(m):
        idx = -1
        # find smallest index >= j with A[idx] == B[i]
        k = j
        while k < n:
            if A[k] == B[i]:
                idx = k
                break
            k += 1
        if idx == -1:
            sys.stdout.write("No")
            return
        p.append(idx)
        j = idx + 1

    # Rightmost subsequence positions (greedy latest)
    r = [0] * m
    j = n - 1
    for i in range(m - 1, -1, -1):
        idx = -1
        k = j
        while k >= 0:
            if A[k] == B[i]:
                idx = k
                break
            k -= 1
        r[i] = idx  # guaranteed valid since leftmost succeeded
        j = idx - 1

    if p != r:
        sys.stdout.write("Yes")
    else:
        sys.stdout.write("No")

if __name__ == "__main__":
    main()
