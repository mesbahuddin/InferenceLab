import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0]); m = int(data[1])
    A = list(map(int, data[2:2 + n]))
    B = list(map(int, data[2 + n:2 + n + m]))

    # Leftmost greedy matching (componentwise minimal valid matching)
    pos = []
    j = 0
    for i, x in enumerate(A):
        if x == B[j]:
            pos.append(i)
            j += 1
            if j == m:
                break
    if j < m:
        print("No")
        return

    # Rightmost greedy matching (componentwise maximal valid matching)
    pos2 = [-1] * m
    j = m - 1
    for i in range(n - 1, -1, -1):
        if A[i] == B[j]:
            pos2[j] = i
            j -= 1
            if j < 0:
                break

    # If the minimal and maximal matchings differ, there are at least two.
    print("Yes" if pos != pos2 else "No")

if __name__ == "__main__":
    main()
