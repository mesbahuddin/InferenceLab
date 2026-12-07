MOD = 998244353
from math import comb

def components(W,H,L,R,D,U):
    # f(a,b) = C(a+b+2,a+1)-1 : full-grid paths ending at (a,b) from any start
    # G(dx,dy) = C(dx+dy+2,dx+1)-1 : paths from fixed start over dx,dy box
    def f(a,b): return comb(a+b+2,a+1)-1 if a>=0 and b>=0 else 0
    def G(dx,dy): return comb(dx+dy+2,dx+1)-1
    Total = sum(f(x,y) for x in range(W+1) for y in range(H+1))
    S1 = sum(f(L-1,y)*G(W-L,H-y) for y in range(D,U+1) if L>=1)
    S2 = sum(f(x,D-1)*G(R-x,H-D) for x in range(L,R+1) if D>=1)
    S3 = sum(G(W-x,H-y) for x in range(L,R+1) for y in range(D,U+1))
    return Total, S1, S2, S3

def avoid_dp(W,H,L,R,D,U):
    tot=0
    prev=[0]*(H+1)
    for x in range(W+1):
        cur=[0]*(H+1)
        for y in range(H+1):
            if not(L<=x<=R and D<=y<=U):
                v=1+(prev[y] if x else 0)+(cur[y-1] if y else 0)
            else: v=0
            cur[y]=v
        tot+=sum(cur); prev=cur
    return tot

import itertools
for (W,H,L,R,D,U) in [(4,3,1,2,2,3),(2,1,1,1,0,0),(3,3,1,2,1,2),(2,2,0,1,0,1),(3,2,1,3,0,1)]:
    T,S1,S2,S3 = components(W,H,L,R,D,U)
    av = avoid_dp(W,H,L,R,D,U)
    print((W,H,L,R,D,U), "total",T,"S1",S1,"S2",S2,"S3",S3, "formula:",T-S1-S2-S3, "dp:",av)
