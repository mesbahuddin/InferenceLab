import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = [int(x) for x in data[1:1 + n]]
    cnt = Counter(a)
    best_val = -1
    best_idx = -1
    for i in range(n):
        v = a[i]
        if cnt[v] == 1 and v > best_val:
            best_val = v
            best_idx = i + 1
    print(best_idx if best_val != -1 else -1)

main()