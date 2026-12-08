import sys
from math import comb
sys.path.insert(0,'.')
from brute import solve_brute, t_full

MOD=998244353

def P(w,h):
    """number of monotone paths contained in a w x h grid of cells"""
    if w<=0 or h<=0: return 0
    return comb(w+h+2,w+1)-w*h-w-h-2

def formula(W,H,L,R,D,U):
    def rect(x1,x2,y1,y2):
        w=x2-x1+1; h=y2-y1+1
        return P(w,h) if w>0 and h>0 else 0
    Le  = rect(0, L-1, 0, H)
    Ri  = rect(R+1, W, 0, H)
    B   = rect(0, W, 0, D-1)
    T   = rect(0, W, U+1, H)
    BL  = rect(0, L-1, 0, D-1)
    TL  = rect(0, L-1, U+1, H)
    BR  = rect(R+1, W, 0, D-1)
    TR  = rect(R+1, W, U+1, H)
    return Le+Ri+B+T-BL-TL-BR-TR

import random
random.seed(1)
for trial in range(30):
    W=random.randint(0,6); H=random.randint(0,6)
    L=random.randint(0,W); R=random.randint(L,W)
    D=random.randint(0,H); U=random.randint(D,H)
    a=solve_brute(W,H,L,R,D,U); b=formula(W,H,L,R,D,U)
    print(W,H,L,R,D,U, a, b, "OK" if a==b else "MISMATCH")