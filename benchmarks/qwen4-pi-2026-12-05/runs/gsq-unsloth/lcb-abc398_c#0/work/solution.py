import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1 + n]
    cnt = Counter(a)
    best = -1
    best_label = -1
    for i, v in enumerate(a):
        if cnt[v] == 1 and int(v) > best:
            best = int(v)
            best_label = i + 1
    print(best_label)

main()