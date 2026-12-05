import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    # Greedy leftmost match (earliest positions)
    left = []
    j = 0
    for i in range(n):
        if j < m and A[i] == B[j]:
            left.append(i)
            j += 1
        if j == m:
            break
    if j < m:
        print("No")
        return

    # Greedy rightmost match (latest positions)
    right = [-1] * m
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and A[i] == B[j]:
            right[j] = i
            j -= 1
        if j < 0:
            break

    if left != right:
        print("Yes")
    else:
        print("No")

if __name__ == "__main__":
    main()
