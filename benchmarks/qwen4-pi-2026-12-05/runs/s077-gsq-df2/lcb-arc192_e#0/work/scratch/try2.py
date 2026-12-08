import sys, random
from math import comb
sys.path.insert(0,'.')
from brute import solve_brute

def P(w,h):
    """# monotone paths contained in a w x h grid of cells"""
    if w<=0 or h<=0: return 0
    return comb(w+h+2,w+1)-w*h-w-h-2

def formula(W,H,L,R,D,U):
    # Route R: paths inside L_R = [0,W]x[0,D-1] u [R+1,W]x[D,H]
    N_R = P(W+1, D) + P(W-R, H-D+1) - P(W-R, D)
    # Route L: paths inside L_L = [0,L-1]x[0,H] u [L,W]x[U+1,H]
    N_L = P(L, H+1) + P(W-L+1, H-U) - P(L, H-U)
    N_BL = P(L, D)              # single state (0,0): all cells x<L, y<D
    N_TR = P(W-R, H-U)          # single state (2,2): all cells x>R, y>U
    return N_R + N_L - N_BL - N_TR

random.seed(7)
bad=0
for t in range(60):
    W=random.randint(0,7); H=random.randint(0,7)
    L=random.randint(0,W); R=random.randint(L,W)
    D=random.randint(0,H); U=random.randint(D,H)
    a=solve_brute(W,H,L,R,D,U); b=formula(W,H,L,R,D,U)
    if a!=b:
        bad+=1
        print("MISMATCH",W,H,L,R,D,U,a,b)
print("done, mismatches:",bad)

# samples
for (W,H,L,R,D,U,exp) in [(4,3,1,2,2,3,192),(10,12,4,6,8,11,4519189),(192,25,0,2,0,9,675935675)]:
    print(W,H,L,R,D,U, formula(W,H,L,R,D,U), exp, formula(W,H,L,R,D,U)%998244353==exp)