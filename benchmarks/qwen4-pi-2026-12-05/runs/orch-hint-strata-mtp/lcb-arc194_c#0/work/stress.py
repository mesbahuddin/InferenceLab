import random
import subprocess
import sys

def gen(cmax):
    n = random.randint(1, 6)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    C = [random.randint(1, cmax) for _ in range(n)]
    return "\n".join(map(str, [n, " ".join(map(str, A)), " ".join(map(str, B)), " ".join(map(str, C))])) + "\n"

def run(script, inp):
    p = subprocess.run([sys.executable, script], input=inp.encode(), capture_output=True)
    return p.stdout.decode().strip()

def main():
    trials = 500
    mismatches = 0
    for t in range(trials):
        cmax = 1000 if t % 5 == 0 else 10
        inp = gen(cmax)
        s = run("solution.py", inp)
        b = run("brute.py", inp)
        if s != b:
            mismatches += 1
            if mismatches == 1:
                print("First mismatching input:")
                print(inp)
                print("solution.py:", s)
                print("brute.py:  ", b)
    print(f"Trials: {trials}, mismatches: {mismatches}")

if __name__ == "__main__":
    main()