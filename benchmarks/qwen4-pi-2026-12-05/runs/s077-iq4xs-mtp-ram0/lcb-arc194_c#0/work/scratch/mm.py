import heapq

def solve_path(A, B, C):
    N = len(A)
    start = tuple(A); target = tuple(B)
    INF = float('inf')
    dist = {start: 0}; parent = {start: None}
    pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if s == target:
            path=[]; cur=s
            while parent[cur] is not None: path.append(cur); cur=parent[cur]
            path.reverse(); return d, path
        if d > dist.get(s, INF): continue
        for i in range(N):
            ns = list(s); ns[i] ^= 1; ns = tuple(ns)
            nd = d + sum(ns[k]*C[k] for k in range(N))
            if nd < dist.get(ns, INF):
                dist[ns]=nd; parent[ns]=s; heapq.heappush(pq,(nd,ns))
    return None, None

def cat(i,A,B):
    if A[i]==1 and B[i]==0: return 'X'
    if A[i]==0 and B[i]==1: return 'Y'
    if A[i]==1 and B[i]==1: return 's1'
    return 's0'

A=[0, 1, 1, 0, 1]; B=[0, 0, 1, 1, 0]; C=[8, 1, 7, 2, 9]
print("cats:", [cat(i,A,B) for i in range(5)], "C:", C)
d, path = solve_path(A,B,C)
print("opt", d, "T", len(path))
# reconstruct flips
flips=[]
prev=tuple(A)
for st in path:
    for i in range(len(A)):
        if st[i]!=prev[i]: flips.append(i); break
    prev=st
print("flips:", flips)
m=[0]*len(A)
for st in path:
    for i in range(len(A)):
        if st[i]: m[i]+=1
print("mults:", m)