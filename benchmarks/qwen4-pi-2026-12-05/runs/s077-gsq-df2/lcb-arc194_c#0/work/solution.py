import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1 + n]
    B = data[1 + n:1 + 2 * n]
    C = data[1 + 2 * n:1 + 3 * n]

    const = 0            # sum of C_k * B_k over matched positions
    m = 0                # number of differing positions
    s10 = []             # C over positions with A=1,B=0
    s01 = 0              # sum of C over positions with A=0,B=1 (= sum C_i B_i over D)

    one = b'1'
    for i in range(n):
        a = A[i]; b = B[i]
        if a == b:
            if b == one:
                const += int(C[i])
        else:
            m += 1
            c = int(C[i])
            if a == one:      # flip 1 -> 0
                s10.append(c)
            else:             # flip 0 -> 1; also C_i*B_i = C_i
                s01 += c

    # Flip all 1->0 positions first, in decreasing C order (pos-weight C_i*A_i).
    s10.sort(reverse=True)
    ans = m * const + s01 + sum(i * c for i, c in enumerate(s10))
    print(ans)

main()