import sys

def main():
    data = sys.stdin.buffer.read().split()
    N, M = int(data[0]), int(data[1])
    A = data[2:2 + N]
    B = data[2 + N:2 + N + M]
    # Keep as bytes for fast comparison
    if len(A) != N or len(B) != M:
        print("No")
        return

    INF = N + 1
    # e[t] = smallest index such that B[:t] is a subsequence of A[:e[t]] (greedy left)
    e = [INF] * (M + 1)
    e[0] = 0
    j = 1
    for i in range(1, N + 1):
        if j <= M and B[j - 1] == A[i - 1]:
            e[j] = i
            j += 1
            if j > M:
                break

    # s[t] = largest index such that B[t:] is a subsequence of A[s[t]:] (greedy right)
    # s[M+1] = 0
    s = [0] * (M + 2)
    j = M
    for i in range(N, 0, -1):
        if j >= 1 and B[j - 1] == A[i - 1]:
            s[j] = i
            j -= 1

    # At least two embeddings exist iff some t has e[t] < s[t]
    for t in range(1, M + 1):
        if e[t] < s[t]:
            print("Yes")
            return
    print("No")

main()