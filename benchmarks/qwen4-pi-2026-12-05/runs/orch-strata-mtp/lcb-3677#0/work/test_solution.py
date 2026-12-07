import json
import random
import time
import sys

from solution import Solution


def brute_force(coins):
    """Enumerate all monotone paths; on each path neutralize up to 2 negatives."""
    m = len(coins)
    n = len(coins[0])
    best = None

    def dfs(i, j, cells):
        nonlocal best
        if i == m - 1 and j == n - 1:
            cells = cells + [(i, j)]
            vals = [coins[a][b] for a, b in cells]
            negs = sorted(v for v in vals if v < 0)
            total = sum(vals)
            # neutralizing a negative v adds -v; try all choices of up to 2
            for k in range(min(3, len(negs) + 1)):
                s = total
                for v in negs[:k]:
                    s += -v
                if best is None or s > best:
                    best = s
            return
        cells.append((i, j))
        if i + 1 < m:
            dfs(i + 1, j, cells)
        if j + 1 < n:
            dfs(i, j + 1, cells)
        cells.pop()

    dfs(0, 0, [])
    return best


def main():
    # 1) sample tests
    with open('samples/samples.json') as f:
        samples = json.load(f)
    sol = Solution()
    all_pass = True
    for idx, t in enumerate(samples):
        args = [json.loads(line) for line in t['input'].strip().splitlines()]
        expected = json.loads(t['output'])
        got = sol.maximumAmount(*args)
        ok = got == expected
        all_pass &= ok
        print(f"Sample {idx + 1}: {'PASS' if ok else 'FAIL'} "
              f"(expected {expected}, got {got})")

    # 2) brute-force comparison on 200 random small grids
    random.seed(12345)
    bf_ok = True
    for t in range(200):
        m = random.randint(1, 5)
        n = random.randint(1, 5)
        grid = [[random.randint(-1000, 1000) for _ in range(n)] for _ in range(m)]
        exp = brute_force(grid)
        got = sol.maximumAmount(grid)
        if got != exp:
            bf_ok = False
            print(f"Brute-force test {t}: FAIL grid={grid} expected={exp} got={got}")
            break
    print(f"Brute-force (200 random grids up to 5x5): {'PASS' if bf_ok else 'FAIL'}")

    # 3) timing on 500x500
    grid = [[random.randint(-1000, 1000) for _ in range(500)] for _ in range(500)]
    start = time.perf_counter()
    res = sol.maximumAmount(grid)
    elapsed = time.perf_counter() - start
    print(f"500x500 grid result: {res}")
    print(f"500x500 elapsed: {elapsed:.3f} s")

    if all_pass and bf_ok and elapsed < 2.0:
        print("ALL CHECKS PASSED")
        sys.exit(0)
    else:
        print("SOME CHECKS FAILED")
        sys.exit(1)


if __name__ == '__main__':
    main()