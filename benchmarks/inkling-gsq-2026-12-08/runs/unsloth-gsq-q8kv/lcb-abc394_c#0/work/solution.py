import sys
import heapq

def solve():
    S = sys.stdin.read().strip()
    stack = []
    heap = []
    for c in S:
        stack.append(c)
        m = len(stack)
        if c == 'A' and m >= 2 and stack[m - 2] == 'W':
            heapq.heappush(heap, m - 2)
        while heap:
            i = heapq.heappop(heap)
            if i + 1 >= len(stack):
                continue
            if stack[i] == 'W' and stack[i + 1] == 'A':
                stack[i] = 'A'
                stack[i + 1] = 'C'
                if i >= 1 and stack[i - 1] == 'W':
                    heapq.heappush(heap, i - 1)
    sys.stdout.write(''.join(stack))

if __name__ == '__main__':
    solve()
