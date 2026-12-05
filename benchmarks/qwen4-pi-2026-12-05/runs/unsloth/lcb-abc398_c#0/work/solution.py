import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    cnt = Counter(a)
    best_val = -1
    best_label = -1
    for i, x in enumerate(a, 1):
        if cnt[x] == 1 and x > best_val:
            best_val = x
            best_label = i
    print(best_label)

main()
