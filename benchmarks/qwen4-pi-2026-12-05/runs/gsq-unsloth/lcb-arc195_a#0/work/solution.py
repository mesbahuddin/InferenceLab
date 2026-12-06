import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    # Greedy leftmost embedding of B in A
    left = []
    i = 0
    for k in range(n):
        if i < m and A[k] == B[i]:
            left.append(k)
            i += 1
            if i == m:
                break
    if i < m:
        print("No")
        return

    # Greedy rightmost embedding of B in A
    right = []
    j = m - 1
    for k in range(n - 1, -1, -1):
        if j >= 0 and A[k] == B[j]:
            right.append(k)
            j -= 1
            if j < 0:
                break
    if j >= 0:
        print("No")
        return
    right.reverse()

    print("Yes" if left != right else "No")

main()