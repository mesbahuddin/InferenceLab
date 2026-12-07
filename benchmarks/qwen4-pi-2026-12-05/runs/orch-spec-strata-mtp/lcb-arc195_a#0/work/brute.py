import sys
from itertools import combinations

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); M = int(data[1])
    A = [int(x) for x in data[2:2+N]]
    B = [int(x) for x in data[2+N:2+N+M]]
    count = 0
    for combo in combinations(range(N), M):
        if [A[i] for i in combo] == B:
            count += 1
            if count >= 2:
                break
    print("Yes" if count >= 2 else "No")

main()