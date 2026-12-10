import sys

def main():
    data = sys.stdin.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    A = [int(x) for x in data[idx:idx+N]]; idx += N
    B = [int(x) for x in data[idx:idx+N]]; idx += N
    C = [int(x) for x in data[idx:idx+N]]; idx += N

    D1 = []  # A_i=1 -> B_i=0
    D0 = []  # A_i=0 -> B_i=1
    non_D_sum_C = 0  # sum A_i*C_i for indices not in D (net 0 flips)
    for i in range(N):
        if A[i] != B[i]:
            if A[i] == 1:
                D1.append((C[i], i))
            else:
                D0.append((C[i], i))
        else:
            if A[i] == 1:
                non_D_sum_C += C[i]

    M = len(D1) + len(D0)
    # D1: larger C earlier (position 1..m)
    D1.sort(key=lambda x: -x[0])
    # D0: smaller C earlier (position m+1..M)
    D0.sort(key=lambda x: x[0])

    m = len(D1)
    total = non_D_sum_C * M
    for pos in range(m):
        c = D1[pos][0]
        total += c * pos  # pos(0-indexed) -> pos-1 = pos (0-indexed pos = actual -1)
    # D1 contribution: c*(actual_pos - 1) = c*(0-indexed pos)
    for j in range(len(D0)):
        # actual position = m + j + 1 (1-indexed)
        actual_pos = m + j + 1
        total += D0[j][0] * (M - actual_pos + 1)

    print(total)

if __name__ == "__main__":
    main()
