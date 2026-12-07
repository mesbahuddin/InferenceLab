import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    A = list(map(int, data[2:2+n]))
    B = list(map(int, data[2+n:2+n+m]))

    # Leftmost embedding (greedy from left)
    posL = []
    i = 0
    for idx, a in enumerate(A):
        if i < m and a == B[i]:
            posL.append(idx)
            i += 1
            if i == m:
                break
    if i < m:
        print("No")
        return

    # Rightmost embedding (greedy from right)
    posR = []
    j = m - 1
    for idx in range(n - 1, -1, -1):
        a = A[idx]
        if j >= 0 and a == B[j]:
            posR.append(idx)
            j -= 1
            if j < 0:
                break
    if j >= 0:
        print("No")
        return

    posR.reverse()
    print("Yes" if posL != posR else "No")

main()