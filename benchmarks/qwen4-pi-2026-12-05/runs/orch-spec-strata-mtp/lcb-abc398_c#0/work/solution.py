import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]  # keep as bytes for counting
    cnt = Counter(a)
    best_val = -1
    best_idx = -1
    for i in range(n):
        if cnt[a[i]] == 1:
            v = int(a[i])
            if v > best_val:
                best_val = v
                best_idx = i + 1
    print(best_idx if best_idx != -1 else -1)

main()
