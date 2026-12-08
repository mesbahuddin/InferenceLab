import random, time
from core import cost_for_toggle
from efficient import solve_fast

# Compare solve_fast against brute scan of cost_for_toggle over all t, for larger N
def brute_scan(A,B,C):
    N=len(A)
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    order=sorted(S1,key=lambda i:-C[i])
    best=None
    for t in range(len(S1)+1):
        c=cost_for_toggle(X,Y,S1,order[:t],C,'largest_last')
        if best is None or c<best: best=c
    return best

random.seed(303)
mism=0
for trial in range(150):
    N=random.randint(10,40)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,1000) for _ in range(N)]
    a=brute_scan(A,B,C)
    b=solve_fast(A,B,C)
    if a!=b:
        mism+=1
        if mism<6: print("MISMATCH",a,b,N)
print("fast vs brute_scan mismatches:",mism,"/150")

# Performance test at N=2e5
random.seed(1)
N=200000
A=[random.randint(0,1) for _ in range(N)]
B=[random.randint(0,1) for _ in range(N)]
C=[random.randint(1,1000000) for _ in range(N)]
t0=time.time()
r=solve_fast(A,B,C)
t1=time.time()
print("N=2e5 solve_fast:",r,"in",round(t1-t0,3),"s")