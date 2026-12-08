import sys


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    m = int(data[1])
    A = data[2:2 + n]
    B = data[2 + n:2 + n + m]

    if m > n:
        print("No")
        return

    # Greedy leftmost embedding: earliest possible positions
    left = []
    j = 0
    for i in range(n):
        if j < m and A[i] == B[j]:
            left.append(i)
            j += 1
    if j < m:
        print("No")
        return

    # Greedy rightmost embedding: latest possible positions
    right = [0] * m
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and A[i] == B[j]:
            right[j] = i
            j -= 1
    if j >= 0:
        print("No")
        return

    # If the minimal and maximal embeddings coincide, the embedding is unique.
    print("Yes" if left != right else "No")


main()