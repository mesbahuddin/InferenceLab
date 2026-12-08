import random
from core import cost_for_toggle

random.seed(1)
# Look at Cost(t) shape for instances with several s1
for trial in range(8):
    N=random.randint(6,10)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,20) for _ in range(N)]
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    if len(S1)<3: continue
    S1sorted=sorted(S1,key=lambda i:-C[i])
    costs=[]
    for t in range(len(S1)+1):
        c=cost_for_toggle(X,Y,S1,set(S1sorted[:t]),C,'largest_last')
        costs.append(c)
    print(f"S1 C's={[C[i] for i in S1sorted]} p={len(X)} q={len(Y)}")
    print("  Cost(t):",costs)
    # differences
    diffs=[costs[i+1]-costs[i] for i in range(len(costs)-1)]
    print("  diffs:",diffs)