import sys
import heapq


def main():
    s = sys.stdin.readline().strip()
    n = len(s)
    a = list(s)
    # Min-heap of positions i where a[i] == 'W' and a[i+1] == 'A' (current)
    heap = [i for i in range(n - 1) if a[i] == 'W' and a[i + 1] == 'A']
    heapq.heapify(heap)

    while heap:
        i = heapq.heappop(heap)
        if a[i] == 'W' and a[i + 1] == 'A':
            # Replace leftmost WA with AC (in place)
            a[i] = 'A'
            a[i + 1] = 'C'
            # A new WA can only appear at position i-1 (a new "WA"
            # spanning the left boundary). Positions i and i+1 are now
            # 'A' and 'C', so no WA can start there.
            if i >= 1 and a[i - 1] == 'W':
                heapq.heappush(heap, i - 1)

    sys.stdout.write(''.join(a))


if __name__ == '__main__':
    main()
