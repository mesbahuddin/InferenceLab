import sys
from collections import defaultdict

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    K = []
    freq = []
    val_to_dice = defaultdict(list)
    for i in range(N):
        k = int(data[pos]); pos += 1
        f = defaultdict(int)
        for _ in range(k):
            a = int(data[pos]); pos += 1
            f[a] += 1
        K.append(k)
        freq.append(f)
        for x in f:
            val_to_dice[x].append(i)
    pair_sum = defaultdict(float)
    for x, lst in val_to_dice.items():
        m = len(lst)
        for a in range(m):
            i = lst[a]
            fi = freq[i][x]
            Ki = K[i]
            fi_over_Ki = fi / Ki
            for b in range(a + 1, m):
                j = lst[b]
                Pj = freq[j][x] / K[j]
                pair_sum[(i, j)] += fi_over_Ki * Pj
    ans = max(pair_sum.values()) if pair_sum else 0.0
    sys.stdout.write("{:.15f}".format(ans))

if __name__ == "__main__":
    main()
