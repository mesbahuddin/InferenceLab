import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    a = list(map(int, data[1:1 + n]))
    cnt = Counter(a)
    best_val = -1
    best_idx = -1
    for i, v in enumerate(a, start=1):
        if cnt[v] == 1 and v > best_val:
            best_val = v
            best_idx = i
    print(best_idx)

if __name__ == "__main__":
    main()
