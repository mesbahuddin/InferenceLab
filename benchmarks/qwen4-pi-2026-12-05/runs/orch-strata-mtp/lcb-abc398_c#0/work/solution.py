import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1 + n]))
    cnt = Counter(a)
    best_idx = -1
    best_val = None
    for i, v in enumerate(a):
        if cnt[v] == 1:
            if best_val is None or v > best_val:
                best_val = v
                best_idx = i + 1
    print(best_idx)

main()