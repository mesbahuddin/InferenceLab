import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    A = data[2:2 + n]
    B = data[2 + n:2 + n + m]

    # Greedy leftmost match positions
    left = []
    i = 0
    for p in range(m):
        while i < n and A[i] != B[p]:
            i += 1
        if i == n:
            print("No")
            return
        left.append(i)
        i += 1

    # Greedy rightmost match positions
    right = []
    i = n - 1
    for p in range(m - 1, -1, -1):
        while i >= 0 and A[i] != B[p]:
            i -= 1
        if i < 0:
            print("No")
            return
        right.append(i)
        i -= 1

    right.reverse()
    print("Yes" if left != right else "No")

main()