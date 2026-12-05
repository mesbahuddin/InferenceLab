import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    K = [0]*N
    counts = [dict() for _ in range(N)]
    for i in range(N):
        k = int(data[idx]); idx += 1
        K[i] = k
        for _ in range(k):
            a = int(data[idx]); idx += 1
            counts[i][a] = counts[i].get(a, 0) + 1

    # value -> list of (die, count)
    from collections import defaultdict
    by_val = defaultdict(list)
    for i in range(N):
        for v, c in counts[i].items():
            by_val[v].append((i, c))

    num = [[0]*N for _ in range(N)]
    for lst in by_val.values():
        m = len(lst)
        for a in range(m):
            i, ci = lst[a]
            for b in range(a+1, m):
                j, cj = lst[b]
                num[i][j] += ci*cj
                num[j][i] += ci*cj

    best = 0.0
    for i in range(N):
        Ki = K[i]
        for j in range(i+1, N):
            p = num[i][j] / (Ki * K[j])
            if p > best:
                best = p
    print("{:.12f}".format(best))

if __name__ == "__main__":
    main()
