import random
import subprocess
import sys

sys.path.insert(0, ".")
from brute import brute

random.seed(12345)

def gen():
    W = random.randint(1, 3)
    cells = [(x, y) for x in range(1, W + 1) for y in range(1, 7)]
    random.shuffle(cells)
    N = random.randint(1, len(cells))
    blocks = list(cells[:N])
    random.shuffle(blocks)
    Q = random.randint(1, 10)
    queries = [(random.randint(1, 15), random.randint(1, N)) for _ in range(Q)]
    return N, W, blocks, queries

def write_input(N, W, blocks, queries):
    lines = [f"{N} {W}"]
    for x, y in blocks:
        lines.append(f"{x} {y}")
    lines.append(str(len(queries)))
    for t, a in queries:
        lines.append(f"{t} {a}")
    return "\n".join(lines) + "\n"

fails = 0
TESTS = 800
for it in range(TESTS):
    N, W, blocks, queries = gen()
    inp = write_input(N, W, blocks, queries)
    expected = brute(N, W, blocks, queries)
    got = subprocess.run([sys.executable, "solution.py"], input=inp,
                         capture_output=True, text=True).stdout.strip()
    exp = "\n".join(expected)
    if got != exp:
        fails += 1
        print("MISMATCH on test", it)
        print(inp)
        print("expected:", expected)
        print("got:", got.split())
        if fails >= 3:
            break

print(f"done: {TESTS} tests, {fails} mismatches")