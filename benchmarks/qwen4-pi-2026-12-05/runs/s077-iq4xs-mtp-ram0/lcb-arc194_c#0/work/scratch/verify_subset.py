import random
from itertools import combinations
from core import solve_dijkstra, cost_for_toggle

random.seed(9)
mis_subset=0
mis_topt=False
mis_ascfirst=0
for trial in range(400):
    N=random.randint(2,7)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,9) for _ in range(N)]
    opt=solve_dijkstra(A,B,C)
    Nn=len(A)
    X=[i for i in range(Nn) if A[i]==1 and B[i]==0]
    Y=[i for i in range(Nn) if A[i]==0 and B[i]==1]
    S1=[i for i in range(Nn) if A[i]==1 and B[i]==1]
    best=None
    for r in range(len(S1)+1):
        for combo in combinations(S1,r):
            c=cost_for_toggle(X,Y,S1,set(combo),C,'largest_last')
            if best is None or c<best: best=c
    if best!=opt:
        mis_subset+=1
        if mis_subset<=5: print("SUBSET MISMATCH",A,B,C,"opt",opt,"bestsubset",best)
    S1sorted=sorted(S1,key=lambda i:-C[i])
    besttop=None
    for t in range(len(S1)+1):
        c=cost_for_toggle(X,Y,S1,set(S1sorted[:t]),C,'largest_last')
        if besttop is None or c<besttop: besttop=c
    if besttop!=best:
        mis_topt=True
        print("TOP-T not optimal!",A,B,C,"opt",opt,"bestsubset",best,"besttop",besttop)
    # ascending order largest_first
    bestaf=None
    for t in range(len(S1)+1):
        c=cost_for_toggle(X,Y,S1,set(S1sorted[:t]),C,'largest_first')
        if bestaf is None or c<bestaf: bestaf=c
    if bestaf!=opt: mis_ascfirst+=1
print("subset mismatches:",mis_subset,"/400")
print("top-t not optimal:",mis_topt)
print("asc-first mismatches:",mis_ascfirst,"/400")