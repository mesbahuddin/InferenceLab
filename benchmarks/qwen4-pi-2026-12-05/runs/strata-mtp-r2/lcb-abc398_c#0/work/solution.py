import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    cnt = Counter(a)
    best_val = -1
    best_idx = -1
    for i, v in enumerate(a):
        if cnt[v] == 1:
            val = int(v)
            if val > best_val:
                best_val = val
                best_idx = i + 1
    print(best_idx)

main()
