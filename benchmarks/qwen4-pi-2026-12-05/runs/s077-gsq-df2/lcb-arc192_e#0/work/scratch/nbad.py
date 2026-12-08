from math import comb
import sys
MOD=998244353

def all_paths(W,H):
    """enumerate ALL monotone paths (start at any point) as tuples of points"""
    res=[]
    def gen(x0,y0):
        def rec(x,y,acc):
            acc=acc+[(x,y)]
            res.append(tuple(acc))
            if x+1<=W: rec(x+1,y,acc)
            if y+1<=H: rec(x,y+1,acc)
        rec(x0,y0,[])
    for x in range(W+1):
        for y in range(H+1):
            gen(x,y)
    return res

def qf(x,y,W,H):
    a=W-x;b=H-y
    return comb(a+b+2,a+1)-1

def analyze(W,H,L,R,D,U):
    def block(x,y):
        return (x<L) or (x>R) or (y<D) or (y>U)
    paths=all_paths(W,H)
    print("total full-grid paths:", len(paths))
    # region answer
    reg=sum(1 for p in paths if all(block(x,y) for x,y in p))
    print("region paths:", reg)
    cnt={}
    for p in paths:
        hole=[pt for pt in p if not block(*pt)]
        if hole:
            cnt[hole[0]]=cnt.get(hole[0],0)+1
    # region paths ending at each point
    g={}
    for p in paths:
        if all(block(x,y) for x,y in p):
            g[p[-1]]=g.get(p[-1],0)+1
    print("N_bad brute:", sum(cnt.values()))
    formula_A=sum(qf(x,y,W,H) for x in range(L,R+1) for y in range(D,U+1))
    tot_f=formula_A
    for c in sorted(cnt):
        x,y=c
        f=qf(x,y,W,H)
        if x-1>=0 and (x-1,y) in g: f+=g[(x-1,y)]*qf(x,y,W,H)
        if y-1>=0 and (x,y-1) in g: f+=g[(x,y-1)]*qf(x,y,W,H)
        tot_f+=f
        print(" ",c,"brute",cnt[c],"formula",f,"OK" if cnt[c]==f else "<<< MISMATCH")
    print("N_bad formula total:", tot_f)

if __name__=="__main__":
    analyze(*map(int,sys.argv[1:7]))