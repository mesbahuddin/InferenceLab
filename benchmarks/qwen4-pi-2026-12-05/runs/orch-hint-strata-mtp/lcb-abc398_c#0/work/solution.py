import sys
from collections import Counter

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    cnt = Counter(a)
    best = -1
    best_val = -1
    for i in range(1, n+1):
        if cnt[a[i-1]] == 1:
            v = int(a[i-1])
            if v > best_val:
                best_val = v
                best = i
    print(best)

main()
