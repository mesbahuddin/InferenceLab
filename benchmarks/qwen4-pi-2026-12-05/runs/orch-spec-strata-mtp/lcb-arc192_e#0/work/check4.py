from math import comb
def f(a,b): return comb(a+b+2,a+1)-1 if a>=0 and b>=0 else 0
def G(dx,dy): return comb(dx+dy+2,dx+1)-1

def formula(W,H,L,R,D,U):
    Total = sum(f(x,y) for x in range(W+1) for y in range(H+1))
    S1 = sum(f(L-1,y)*G(W-L,H-y) for y in range(D,U+1) if L>=1)
    S2 = sum(f(x,D-1)*G(W-x,H-D) for x in range(L,R+1) if D>=1)
    S3 = sum(G(W-x,H-y) for x in range(L,R+1) for y in range(D,U+1))
    return (Total-S1-S2-S3)

def avoid_dp(W,H,L,R,D,U):
    tot=0; prev=[0]*(H+1)
    for x in range(W+1):
        cur=[0]*(H+1)
        for y in range(H+1):
            if not(L<=x<=R and D<=y<=U):
                cur[y]=1+(prev[y] if x else 0)+(cur[y-1] if y else 0)
            else: cur[y]=0
        tot+=sum(cur); prev=cur
    return tot

cases=[(4,3,1,2,2,3),(2,1,1,1,0,0),(3,3,1,2,1,2),(2,2,0,1,0,1),(3,2,1,3,0,1),
       (3,3,0,2,1,2),(3,3,2,3,2,3),(1,1,0,0,0,0),(2,3,0,0,1,2),(3,2,3,3,0,1)]
ok=True
for c in cases:
    a,b=formula(*c),avoid_dp(*c)
    ok &= a==b
    print(c, a, b, "OK" if a==b else "MISMATCH")
print("all ok:", ok)
# samples
for i,(exp) in [(1,192),(2,4519189),(3,675935675)]:
    W,H,L,R,D,U=map(int,open(f"samples/{i}.in").read().split())
    print(i, formula(W,H,L,R,D,U), exp)
