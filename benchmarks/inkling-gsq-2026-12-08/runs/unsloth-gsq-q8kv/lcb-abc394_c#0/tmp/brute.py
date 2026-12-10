import random, sys
def brute(S):
    s = list(S)
    while True:
        found = -1
        for i in range(len(s) - 1):
            if s[i] == 'W' and s[i+1] == 'A':
                found = i
                break
        if found == -1:
            return ''.join(s)
        s[found] = 'A'
        s[found+1] = 'C'

def fast(S):
    import heapq
    stack = []
    heap = []
    for c in S:
        stack.append(c)
        m = len(stack)
        if c == 'A' and m >= 2 and stack[m-2] == 'W':
            heapq.heappush(heap, m-2)
        while heap:
            i = heapq.heappop(heap)
            if i + 1 >= len(stack):
                continue
            if stack[i] == 'W' and stack[i+1] == 'A':
                stack[i] = 'A'
                stack[i+1] = 'C'
                if i >= 1 and stack[i-1] == 'W':
                    heapq.heappush(heap, i-1)
    return ''.join(stack)

random.seed(0)
for trial in range(3000):
    n = random.randint(1, 60)
    S = ''.join(random.choice('WACBD') for _ in range(n))
    if brute(S) != fast(S):
        print('MISMATCH', S, brute(S), fast(S))
        break
else:
    print('all random small tests pass')
