import sys
import heapq

def main():
    data = sys.stdin.read().split()
    if not data:
        return
    s = data[0]
    n = len(s)
    chars = list(s)

    heap = []
    for i in range(n - 1):
        if chars[i] == 'W' and chars[i + 1] == 'A':
            heapq.heappush(heap, i)

    while heap:
        i = heapq.heappop(heap)
        # stale entry check
        if i >= n - 1:
            continue
        if chars[i] != 'W' or chars[i + 1] != 'A':
            continue
        # replace WA at i with AC
        chars[i] = 'A'
        chars[i + 1] = 'C'
        # new occurrence may appear ending at position i (i-1, i)
        if i > 0 and chars[i - 1] == 'W' and chars[i] == 'A':
            heapq.heappush(heap, i - 1)

    sys.stdout.write(''.join(chars))

if __name__ == '__main__':
    main()
