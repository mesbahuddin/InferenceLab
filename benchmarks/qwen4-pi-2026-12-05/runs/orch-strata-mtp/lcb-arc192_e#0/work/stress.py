import subprocess, random
random.seed(12345)
cases = []
# edge cases: full grid (no effective hole), hole covering borders, single point
cases += [(0,0,0,0,0,0),(1,1,0,0,0,0),(1,1,0,1,0,1),(1,1,1,1,1,1)]
for _ in range(800):
    W = random.randint(0,7); H = random.randint(0,7)
    L = random.randint(0,W); R = random.randint(L,W)
    D = random.randint(0,H); U = random.randint(D,H)
    cases.append((W,H,L,R,D,U))
bad = 0
for i,(W,H,L,R,D,U) in enumerate(cases):
    inp = f"{W} {H} {L} {R} {D} {U}\n"
    a = subprocess.run(["python","solution.py"],input=inp,capture_output=True,text=True).stdout.strip()
    b = subprocess.run(["python","brute.py"],input=inp,capture_output=True,text=True).stdout.strip()
    if a != b:
        bad += 1
        print("MISMATCH", inp, "sol:", a, "brute:", b)
        if bad > 5: break
print("done, cases:", len(cases), "mismatches:", bad)
