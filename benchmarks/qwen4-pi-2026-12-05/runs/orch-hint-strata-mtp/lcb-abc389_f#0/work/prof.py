import sys, time
t0=time.perf_counter()
data = sys.stdin.buffer.read().split()
t1=time.perf_counter(); print("read+split", t1-t0)
p=0; N=int(data[p]); p+=1
V=500000; size=1<<20
NEG=-(1<<60); INF=1<<60
t2=time.perf_counter()
M=[0]*(2*size); lz=[0]*(2*size)
for x in range(1,V+1): M[size+x]=x
M[size]=NEG
for i in range(V+1,size): M[size+i]=NEG
t3=time.perf_counter(); print("leaf init", t3-t2)
for v in range(size-1,0,-1):
    l=M[v+v]; r=M[v+v+1]; M[v]= l if l>=r else r
t4=time.perf_counter(); print("tree build", t4-t3)
diff=[0]*(V+3)
for _ in range(N):
    L=int(data[p]); R=int(data[p+1]); p+=2
    if M[1]>=L:
        v=1; acc=0
        while v<size:
            acc+=lz[v]; v2=v+v
            v = v2 if acc+M[v2]>=L else v2+1
        a=v-size
    else: a=-1
    if a!=-1:
        RL=R+1; v=1; acc=0
        while v<size:
            acc+=lz[v]; v2=v+v
            v = v2 if acc+M[v2]>=RL else v2+1
        c=v-size; b=c-1
        if b>V: b=V
        if a<=b:
            diff[a]+=1; diff[b+1]-=1
            l=a+size; r=b+size+1; la=l; ra=r
            while l<r:
                if l&1: lz[l]+=1; M[l]+=1; l+=1
                if r&1: r-=1; lz[r]+=1; M[r]+=1
                l>>=1; r>>=1
            v=la>>1
            while v:
                lf=M[v+v]; rt=M[v+v+1]; M[v]=lz[v]+(lf if lf>=rt else rt); v>>=1
            v=(ra-1)>>1
            while v:
                lf=M[v+v]; rt=M[v+v+1]; M[v]=lz[v]+(lf if lf>=rt else rt); v>>=1
t5=time.perf_counter(); print("contest loop", t5-t4)
Q=int(data[p]); p+=1
c=0
for x in range(1,V+1):
    c+=diff[x]; diff[x]=c
t6=time.perf_counter(); print("prefix", t6-t5)
out=[]
for i in range(Q):
    x=int(data[p+i]); out.append(str(x+diff[x]))
t7=time.perf_counter(); print("queries", t7-t6)
s="\n".join(out)
t8=time.perf_counter(); print("join", t8-t7)
sys.stdout.buffer.write(s.encode())
