import random, subprocess, sys

def gen(seed):
    rng=random.Random(seed)
    N=rng.randint(1,12)
    W=rng.randint(1,min(N,5))
    # random blocks, ensure distinct (x,y)
    cells=set()
    while len(cells)<N:
        x=rng.randint(1,W); y=rng.randint(1,8)
        cells.add((x,y))
    blocks=list(cells)
    Q=rng.randint(1,15)
    queries=[]
    for j in range(Q):
        T=rng.randint(1,20); A=rng.randint(1,N)
        queries.append((T,A))
    lines=[f"{N} {W}"]
    for (x,y) in blocks: lines.append(f"{x} {y}")
    lines.append(str(Q))
    for (T,A) in queries: lines.append(f"{T} {A}")
    return "\n".join(lines)+"\n"

def run(prog, inp):
    p=subprocess.run([sys.executable,prog],input=inp,capture_output=True,text=True)
    return p.stdout.strip()

mismatch=0
for seed in range(3000):
    inp=gen(seed)
    a=run("brute.py",inp)
    b=run("solution.py",inp)
    if a!=b:
        mismatch+=1
        if mismatch<=5:
            print("MISMATCH seed",seed)
            print("input:\n"+inp)
            print("brute:\n"+a)
            print("sol:\n"+b)
print("total mismatches:",mismatch,"/3000")