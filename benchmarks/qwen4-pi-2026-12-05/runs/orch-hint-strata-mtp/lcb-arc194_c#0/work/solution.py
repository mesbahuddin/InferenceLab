import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    A = [int(next(it)) for _ in range(n)]
    B = [int(next(it)) for _ in range(n)]
    C = [int(next(it)) for _ in range(n)]

    # P0 = sum(A_i * C_i)
    P0 = 0
    for a, c in zip(A, C):
        if a:
            P0 += c

    D = []  # mandatory off: A=1, B=0
    U = []  # mandatory on:  A=0, B=1
    O = []  # optional pair: A=1, B=1
    for a, b, c in zip(A, B, C):
        if a == 1 and b == 0:
            D.append(c)
        elif a == 0 and b == 1:
            U.append(c)
        elif a == 1 and b == 1:
            O.append(c)
        # a==0 and b==0 is ignored

    D.sort()
    U.sort()
    O.sort(reverse=True)

    d = len(D)
    u = len(U)

    # prefix sums
    prefD = [0] * (d + 1)
    for i in range(d):
        prefD[i + 1] = prefD[i] + D[i]
    prefU = [0] * (u + 1)
    for i in range(u):
        prefU[i + 1] = prefU[i] + U[i]

    totalD = prefD[d]

    # initial weighted sums for X=D (descending) and Y=U (ascending)
    # Sn = sum_{i=0}^{d-1} (i+1) * D[i]  (D ascending, smallest gets coeff 1)
    Sn = 0
    for i in range(d):
        Sn += (i + 1) * D[i]
    # Sp = sum_{i=0}^{u-1} (u-i) * U[i]  (U ascending, smallest gets coeff u)
    Sp = 0
    for i in range(u):
        Sp += (u - i) * U[i]

    t = 0          # number of optional values currently selected
    sumS = 0       # sum of selected optional values
    p = d
    q = u
    N = totalD

    best = (p + q) * P0 - q * N - Sn + Sp

    # two pointers as O goes from large to small
    ptr_D = d      # D[ptr_D:] are >= current v
    ptr_U = u      # U[:ptr_U] are <= current v

    i = 0
    m = len(O)
    while i < m:
        v = O[i]
        j = i
        while j < m and O[j] == v:
            j += 1
        k = j - i

        # adjust pointers for current v
        while ptr_D > 0 and D[ptr_D - 1] >= v:
            ptr_D -= 1
        while ptr_U > 0 and U[ptr_U - 1] > v:
            ptr_U -= 1

        count_D_ge = d - ptr_D
        sum_D_ge = totalD - prefD[ptr_D]
        count_U_le = ptr_U
        sum_U_le = prefU[ptr_U]

        r = t + count_D_ge          # old X elements >= v
        s = count_U_le              # old Y elements <= v
        sumX_ge = sumS + sum_D_ge
        sumY_le = sum_U_le

        p_old = d + t
        q_old = u + t

        term_n = k * (p_old - r) + k * (k + 1) // 2
        term_p = k * (q_old - s) + k * (k + 1) // 2

        Sn += k * sumX_ge + v * term_n
        Sp += k * sumY_le + v * term_p

        t += k
        sumS += k * v
        p = d + t
        q = u + t
        N = totalD + sumS

        cost = (p + q) * P0 - q * N - Sn + Sp
        if cost < best:
            best = cost

        i = j

    sys.stdout.write(str(best))

if __name__ == "__main__":
    main()