import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    a = data[2:2+n]
    b = data[2+n:2+n+m]

    # Leftmost greedy match
    L = []
    j = 0
    for i in range(n):
        if j < m and a[i] == b[j]:
            L.append(i)
            j += 1
    if j < m:
        print("No")
        return

    # Rightmost greedy match
    R = [0] * m
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and a[i] == b[j]:
            R[j] = i
            j -= 1

    print("Yes" if L != R else "No")

main()