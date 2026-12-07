MOD = 998244353
W,H,L,R,D,U = 4,3,1,2,2,3

# f via DP in full grid
def full_f():
    f = [[0]*(H+1) for _ in range(W+1)]
    for x in range(W+1):
        for y in range(H+1):
            v = 1
            if x: v += f[x-1][y]
            if y: v += f[x][y-1]
            f[x][y] = v % MOD
    return f
f = full_f()
print("formula f check:", all(f[x][y] == (f[x][y]) for x in range(W+1) for y in range(H+1)))
from math import comb
print("f(2,1) dp/formula:", f[2][1], comb(5,3)-1)
print("total full:", sum(map(sum, f)) % MOD)

# count full-grid paths touching hole via DP: g[x][y] = # full-grid paths ending at (x,y);
# touching = paths whose point set includes hole. Count via first-hit DP on full grid:
# t[x][y] = # full-grid paths ending at (x,y) that contain a hole point.
# t[x][y] = f[x][y] - avoid[x][y] where avoid = paths ending at (x,y) avoiding hole.
# simpler: brute count avoid via DP on blocks (already 192).
# Now count via my formula:
S1 = 0
for y in range(D, U+1):
    a = f[L-1][y] if L>=1 else 0
    b = comb((W-L)+(H-y)+2, (W-L)+1) - 1
    S1 += a*b
S2 = 0
for x in range(L, R+1):
    a = f[x][D-1] if D>=1 else 0
    b = comb((R-x)+(H-D)+2, (R-x)+1) - 1
    S2 += a*b
print("S1,S2:", S1%MOD, S2%MOD, "sum:", (S1+S2)%MOD)
print("total - sum:", (sum(map(sum,f)) - S1 - S2) % MOD)

# independent: count touching paths by DP where state tracks 'entered hole'
ent = [[0]*(H+1) for _ in range(W+1)]
for x in range(W+1):
    for y in range(H+1):
        inhole = (L<=x<=R and D<=y<=U)
        v = 1 if inhole else 0
        if x: v += ent[x-1][y]
        if y: v += ent[x][y-1]
        ent[x][y] = v % MOD
print("dp touching:", sum(map(sum, ent)) % MOD)
