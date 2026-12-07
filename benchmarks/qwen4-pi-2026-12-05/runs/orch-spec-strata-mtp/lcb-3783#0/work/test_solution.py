import json
import time
from itertools import permutations
from typing import List

from solution import Solution


def brute_count(n: int) -> int:
    def ok(p):
        return all((p[i] % 2) != (p[i + 1] % 2) for i in range(n - 1))
    return sum(1 for p in permutations(range(1, n + 1)) if ok(p))


def main():
    s = Solution()

    # 1) samples
    with open("samples/samples.json") as f:
        samples = json.load(f)
    for i, t in enumerate(samples):
        args = [int(line) for line in t["input"].splitlines() if line.strip()]
        expected = json.loads(t["output"])
        got = s.permute(*args)
        status = "OK" if got == expected else "FAIL"
        print(f"sample {i} (n={args[0]}, k={args[1]}): {status}")
        assert got == expected, (t, got, expected)

    # 2) brute force n=1..8
    for n in range(1, 9):
        perms = sorted(p for p in permutations(range(1, n + 1))
                       if all((p[i] % 2) != (p[i + 1] % 2) for i in range(n - 1)))
        cnt = len(perms)
        assert cnt == brute_count(n)
        for k in range(1, cnt + 3):  # +2 extra k values must give []
            expected = list(perms[k - 1]) if k <= cnt else []
            got = s.permute(n, k)
            assert got == expected, (n, k, got, expected)
        print(f"brute force n={n}: OK ({cnt} permutations, k=1..{cnt + 2})")

    # 3) timing
    cases = [(100, 10**15), (99, 10**15), (100, 1), (1, 1)]
    for n, k in cases:
        t0 = time.perf_counter()
        r = s.permute(n, k)
        dt = time.perf_counter() - t0
        print(f"permute({n}, {k}): {dt*1000:.4f} ms, result length {len(r)}")
        assert dt < 1.0
        # sanity checks
        assert sorted(r) == list(range(1, n + 1))
        assert all((r[i] % 2) != (r[i + 1] % 2) for i in range(len(r) - 1))

    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()