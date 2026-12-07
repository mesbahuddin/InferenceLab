import json
import itertools
import time
from solution import Solution


def is_alt(p):
    return all((p[i] % 2) != (p[i + 1] % 2) for i in range(len(p) - 1))


def main():
    s = Solution()

    # Sample tests
    with open("samples/samples.json") as f:
        samples = json.load(f)
    all_pass = True
    for idx, t in enumerate(samples):
        args = [json.loads(line) for line in t["input"].splitlines() if line.strip()]
        expected = json.loads(t["output"])
        got = s.permute(*args)
        ok = got == expected
        all_pass &= ok
        print(f"Sample {idx + 1}: n={args[0]}, k={args[1]} -> {'PASS' if ok else 'FAIL'} (got {got}, expected {expected})")

    # Brute-force check
    bf_pass = True
    for n in range(1, 9):
        perms = [p for p in itertools.permutations(range(1, n + 1)) if is_alt(p)]
        count = len(perms)
        for k in range(1, count + 3):
            expected = list(perms[k - 1]) if k <= count else []
            got = s.permute(n, k)
            if got != expected:
                bf_pass = False
                print(f"BRUTE FAIL: n={n}, k={k}: got {got}, expected {expected}")
    print(f"Brute-force check n=1..8: {'PASS' if bf_pass else 'FAIL'}")

    # Timing
    t0 = time.time()
    r = s.permute(100, 10**15)
    t1 = time.time()
    print(f"n=100, k=10**15: {t1 - t0:.3f}s, result length {len(r)}, valid={is_alt(r) if r else 'empty'}, first 10: {r[:10]}")

    t0 = time.time()
    r = s.permute(99, 1)
    t1 = time.time()
    print(f"n=99, k=1: {t1 - t0:.3f}s, result length {len(r)}, valid={is_alt(r)}, first 10: {r[:10]}")

    print(f"Samples: {'ALL PASS' if all_pass else 'FAILURES'}")
    print(f"Brute force: {'ALL PASS' if bf_pass else 'FAILURES'}")


if __name__ == "__main__":
    main()