import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    # Greedy leftmost matching subsequence (positions)
    left = []
    j = 0
    for i, x in enumerate(A):
        if j < m and x == B[j]:
            left.append(i)
            j += 1
            if j == m:
                break
    if j < m:
        sys.stdout.write("No\n")
        return

    # Greedy rightmost matching subsequence (positions)
    right = []
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and A[i] == B[j]:
            right.append(i)
            j -= 1
            if j < 0:
                break
    right.reverse()

    # If leftmost and rightmost position sets differ, there are at least two
    # distinct subsequences. If equal, every matching subsequence must use the
    # same positions, so it is unique.
    sys.stdout.write("Yes\n" if left != right else "No\n")

if __name__ == "__main__":
    main()
