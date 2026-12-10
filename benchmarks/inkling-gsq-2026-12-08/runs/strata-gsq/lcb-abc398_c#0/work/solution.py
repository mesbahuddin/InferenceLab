import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    a = list(map(int, data[1:1 + n]))
    cnt = Counter(a)
    best_val = None
    best_label = -1
    for i, v in enumerate(a):
        if cnt[v] == 1:
            if best_val is None or v > best_val:
                best_val = v
                best_label = i + 1
    print(best_label)

if __name__ == "__main__":
    main()
