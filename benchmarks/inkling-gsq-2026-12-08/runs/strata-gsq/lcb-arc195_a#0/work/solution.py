import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it)); m = int(next(it))
    A = [int(next(it)) for _ in range(n)]
    B = [int(next(it)) for _ in range(m)]

    # Greedy earliest matching
    earliest = []
    p = 0
    for i, x in enumerate(A):
        if p < m and x == B[p]:
            earliest.append(i)
            p += 1
            if p == m:
                break
    if p < m:
        print("No")
        return

    # Greedy latest matching
    latest = []
    p = m - 1
    for i in range(n - 1, -1, -1):
        if p >= 0 and A[i] == B[p]:
            latest.append(i)
            p -= 1
            if p < 0:
                break
    # p<0 means full match; otherwise the earliest check already failed
    latest.reverse()

    print("Yes" if earliest != latest else "No")

if __name__ == "__main__":
    main()
