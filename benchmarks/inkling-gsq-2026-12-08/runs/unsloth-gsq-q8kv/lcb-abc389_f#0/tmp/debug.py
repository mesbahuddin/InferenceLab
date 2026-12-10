import sys
data = open('samples/1.in').read().split()
pos = 0
N = int(data[pos]); pos += 1
contests = []
for i in range(N):
    L = int(data[pos]); R = int(data[pos+1]); pos += 2
    contests.append((L,R))
Q = int(data[pos]); pos += 1
queries = []
for i in range(Q):
    X = int(data[pos]); pos += 1
    queries.append((X,i))
queries.sort(key=lambda t: t[0])
n = len(queries)
g = [x for x,_ in queries]
print("sorted:", queries)
def find_first(t):
    # linear for debug
    for j in range(n):
        if g[j] >= t: return j
    return n
for L,R in contests:
    j1 = find_first(L)
    j_after = find_first(R+1)
    j2 = j_after - 1
    print(f"contest [{L},{R}]: j1={j1} j2={j2}")
    if j1 >= n: continue
    if j2 < j1: continue
    for j in range(j1, j2+1): g[j] += 1
    print("  g =", g)
print("final", g)
ans = [None]*Q
for j in range(n): ans[queries[j][1]] = g[j]
print("answers", ans)
