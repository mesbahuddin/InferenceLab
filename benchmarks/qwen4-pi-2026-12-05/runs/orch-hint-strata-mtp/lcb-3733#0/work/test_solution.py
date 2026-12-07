import json
import random
import time

from solution import Solution


def run_samples():
    sol = Solution()
    with open("samples/samples.json") as f:
        samples = json.load(f)
    all_pass = True
    for idx, t in enumerate(samples):
        args = [json.loads(line) for line in t["input"].strip().splitlines()]
        expected = json.loads(t["output"])
        got = sol.lenOfVDiagonal(*args)
        ok = got == expected
        all_pass &= ok
        print(f"sample {idx}: {'PASS' if ok else 'FAIL'} (expected {expected}, got {got})")
    return all_pass


def brute(grid):
    # exhaustive DFS over every 1-cell, 4 initial directions, at most one CW turn
    n, m = len(grid), len(grid[0])
    dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    cw = {(1, 1): (1, -1), (1, -1): (-1, -1), (-1, -1): (-1, 1), (-1, 1): (1, 1)}
    best = 0

    def dfs(i, j, d, turned, length):
        nonlocal best
        best = max(best, length)
        v = grid[i][j]
        exp = 0 if v == 2 else 2
        # continue straight
        ni, nj = i + d[0], j + d[1]
        if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == exp:
            dfs(ni, nj, d, turned, length + 1)
        # turn clockwise (only once)
        if not turned:
            d2 = cw[d]
            ni, nj = i + d2[0], j + d2[1]
            if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == exp:
                dfs(ni, nj, d2, True, length + 1)

    for i in range(n):
        for j in range(m):
            if grid[i][j] == 1:
                for d in dirs:
                    dfs(i, j, d, False, 1)
    return best


def cross_check(trials=200):
    random.seed(42)
    sol = Solution()
    for t in range(trials):
        n = random.randint(1, 6)
        m = random.randint(1, 6)
        grid = [[random.choice([0, 1, 2]) for _ in range(m)] for _ in range(n)]
        got = sol.lenOfVDiagonal(grid)
        exp = brute(grid)
        if got != exp:
            print(f"MISMATCH on trial {t}: grid={grid} expected={exp} got={got}")
            return False
    print(f"cross-check vs brute force: PASS ({trials} random grids up to 6x6)")
    return True


def timed(n, m, gen):
    random.seed(123)
    grid = gen(n, m)
    sol = Solution()
    t0 = time.perf_counter()
    res = sol.lenOfVDiagonal(grid)
    dt = time.perf_counter() - t0
    return dt, res


if __name__ == "__main__":
    ok = run_samples()
    ok &= cross_check()

    rand500 = timed(500, 500, lambda n, m: [[random.randint(0, 2) for _ in range(m)] for _ in range(n)])
    print(f"random 500x500 (0/1/2 uniform): {rand500[0]:.3f}s, result={rand500[1]}")

    # worst-case-ish: mostly 0/2 checkerboard patterns with scattered 1s
    def worst(n, m):
        g = [[((i + j) % 2) * 2 for j in range(m)] for i in range(n)]
        for i in range(0, n, 3):
            for j in range(0, m, 3):
                g[i][j] = 1
        return g

    w500 = timed(500, 500, worst)
    print(f"worst-ish 500x500 (alternating 0/2 + 1s): {w500[0]:.3f}s, result={w500[1]}")

    print("ALL SAMPLES PASS" if ok else "SOME TESTS FAILED")