import sys
import heapq

def main():
    s = sys.stdin.read().strip()
    n = len(s)
    INF = float('inf')
    # dist[i][p]: min insertions to match s[:i], with next expected char 'i' if p==0 else 'o'
    dist = [[INF] * 2 for _ in range(n + 1)]
    dist[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        d, i, p = heapq.heappop(pq)
        if d > dist[i][p]:
            continue
        exp = 'i' if p == 0 else 'o'
        # insert expected char
        nd = d + 1
        np = 1 - p
        if nd < dist[i][np]:
            dist[i][np] = nd
            heapq.heappush(pq, (nd, i, np))
        # match s[i] if it equals expected char
        if i < n and s[i] == exp:
            np = 1 - p
            if d < dist[i + 1][np]:
                dist[i + 1][np] = d
                heapq.heappush(pq, (d, i + 1, np))
    # end: all matched and next expected is 'i' => even length reached
    print(dist[n][0])

if __name__ == '__main__':
    main()
