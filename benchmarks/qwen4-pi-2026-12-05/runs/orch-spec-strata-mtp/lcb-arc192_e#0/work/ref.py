from math import comb
MOD = 998244353
def ref(W,H,L,R,D,U):
    def f(a,b): return comb(a+b+2,a+1)-1 if a>=0 and b>=0 else 0
    def G(dx,dy): return comb(dx+dy+2,dx+1)-1
    Total = sum(f(x,y) for x in range(W+1) for y in range(H+1))
    S1 = sum(f(L-1,y)*G(W-L,H-y) for y in range(D,U+1) if L>=1)
    S2 = sum(f(x,D-1)*G(W-x,H-D) for x in range(L,R+1) if D>=1)
    S3 = sum(G(W-x,H-y) for x in range(L,R+1) for y in range(D,U+1))
    return (Total-S1-S2-S3)%MOD
