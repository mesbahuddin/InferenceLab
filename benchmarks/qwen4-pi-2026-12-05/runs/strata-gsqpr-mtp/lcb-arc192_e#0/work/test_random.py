import random, subprocess, sys

random.seed(12345)
fails = 0
for t in range(300):
    W = random.randint(0, 6)
    H = random.randint(0, 6)
    L = random.randint(0, W)
    R = random.randint(L, W)
    D = random.randint(0, H)
    U = random.randint(D, H)
    # ensure at least one block
    if (W + 1) * (H + 1) - (R - L + 1) * (U - D + 1) == 0:
        continue
    out = subprocess.run([sys.executable, "solution.py"], input=f"{W} {H} {L} {R} {D} {U}\n",
                         capture_output=True, text=True).stdout.strip()
    exp = subprocess.run([sys.executable, "brute.py", str(W), str(H), str(L), str(R), str(D), str(U)],
                         capture_output=True, text=True).stdout.strip()
    if out != exp:
        print(f"MISMATCH W={W} H={H} L={L} R={R} D={D} U={U}: got {out}, expected {exp}")
        fails += 1
        if fails > 5:
            break
print("done, fails =", fails)