import random
import subprocess
import sys

import brute

def main():
    random.seed(12345)
    fails = 0
    trials = 500
    for t in range(trials):
        n = random.randint(1, 7)
        A = [random.randint(0, 1) for _ in range(n)]
        B = [random.randint(0, 1) for _ in range(n)]
        C = [random.randint(1, 10) for _ in range(n)]
        inp = "%d\n%s\n%s\n%s\n" % (
            n,
            " ".join(map(str, A)),
            " ".join(map(str, B)),
            " ".join(map(str, C)),
        )
        expected = brute.solve(A, B, C)
        got = subprocess.run(
            [sys.executable, "solution.py"],
            input=inp.encode(),
            stdout=subprocess.PIPE,
        )
        got = int(got.stdout)
        if got != expected:
            fails += 1
            print("MISMATCH trial", t)
            print("A =", A)
            print("B =", B)
            print("C =", C)
            print("brute =", expected, "solution =", got)
            if fails > 5:
                break
    print("done: %d trials, %d mismatches" % (trials, fails))
    sys.exit(1 if fails else 0)

main()