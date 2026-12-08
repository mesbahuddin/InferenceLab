import random
from core import cost_for_toggle, solve_dijkstra

# Hypothesis:
# Total(t) = [S_desc_all(t) - Xsum] + [S_asc_desc(t) - Zsum_t] + T*(S1sum - Zsum_t)
# where S_desc_all = sum c*pos over {X U toggle} sorted DESC by C
#       S_asc_desc = sum c*pos over {Y U toggle} sorted DESC by C
#       Zsum_t = sum C over toggle, T = p+q+2t

def total_hyp(X, Y, S1, toggle, C):
    p,q = len(X),len(Y)
    t = len(toggle)
    T = p+q+2*t
    Xsum = sum(C[i] for i in X)
    S1sum = sum(C[i] for i in S1)
    Zsum = sum(C[i] for i in toggle)
    desc = sorted([(C[i]) for i in X] + [C[i] for i in toggle], reverse=True)
    S_desc_all = sum(c*(k+1) for k,c in enumerate(desc))
    asc = sorted([(C[i]) for i in Y] + [C[i] for i in toggle], reverse=True)
    S_asc_desc = sum(c*(k+1) for k,c in enumerate(asc))
    return (S_desc_all - Xsum) + (S_asc_desc - Zsum) + T*(S1sum - Zsum)

random.seed(101)
mism=0
for trial in range(500):
    N=random.randint(2,8)
    A=[random.randint(0,1) for _ in range(N)]
    B=[random.randint(0,1) for _ in range(N)]
    C=[random.randint(1,9) for _ in range(N)]
    X=[i for i in range(N) if A[i]==1 and B[i]==0]
    Y=[i for i in range(N) if A[i]==0 and B[i]==1]
    S1=[i for i in range(N) if A[i]==1 and B[i]==1]
    order=sorted(S1,key=lambda i:-C[i])
    for t in range(len(S1)+1):
        toggle=order[:t]
        a=cost_for_toggle(X,Y,S1,toggle,C,'largest_last')
        b=total_hyp(X,Y,S1,toggle,C)
        if a!=b:
            mism+=1
            if mism<5:
                print("MISMATCH",t,a,b,X,Y,S1,toggle,C)
print("mismatches:",mism,"/500")