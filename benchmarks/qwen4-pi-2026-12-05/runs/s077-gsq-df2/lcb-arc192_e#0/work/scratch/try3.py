import sys, random
from math import comb
sys.path.insert(0,'.')
from brute import solve_brute

def P(w,h):
    if w<=0 or h<=0: return 0
    return comb(w+h+2,w+1)-w*h-w-h-2

def E(x,y,X,Y):
    """# monotone paths in grid [0..X]x[0..Y] (rel) ending at (x,y)"""
    return comb(x+y+2,x+1)-1

def S(x,y,X,Y):
    """# monotone paths in grid of size (X+1)x(Y+1) starting at (x,y)"""
    a=X-x; b=Y-y
    return comb(a+b+2,a+1)-1

def formula(W,H,L,R,D,U):
    N_R = P(W+1, D) + P(W-R, H-D+1)
    for x in range(R+1, W+1):
        N_R += E(x, D-1, W, D-1) * S(x, D, W, H)
    N_L = P(L, H+1) + P(W-L+1, H-U)
    for y in range(U+1, H+1):
        N_L += E(L-1, y, L-1, H) * S(L, y, W, H)
    return N_R + N_L - P(L, D) - P(W-R, H-U)

random.seed(7)
bad=0
for t in range(200):
    W=random.randint(0,7); H=random.randint(0,7)
    L=random.randint(0,W); R=random.randint(L,W)
    D=random.randint(0,H); U=random.randint(D,H)
    a=solve_brute(W,H,L,R,D,U); b=formula(W,H,L,R,D,U)
    if a!=b:
        bad+=1
        if bad<10: print("MISMATCH",W,H,L,R,D,U,a,b)
print("mismatches:",bad)
for (W,H,L,R,D,U,exp) in [(4,3,1,2,2,3,192),(10,12,4,6,8,11,4519189),(192,25,0,2,0,9,675935675)]:
    print(W,H,L,R,D,U, formula(W,H,L,R,D,U)%998244353, exp)