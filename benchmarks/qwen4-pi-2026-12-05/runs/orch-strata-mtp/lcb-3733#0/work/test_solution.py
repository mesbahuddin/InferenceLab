import json
import random
import time

from solution import Solution

DIRS = [(1, 1), (1, -1), (-1, -1), (-1, 1)]


def brute(grid):
    n, m = len(grid), len(grid[0])
    best = 0
    for i in range(n):
        for j in range(m):
            if grid[i][j] != 1:
                continue
            best = max(best, 1)
            for k in range(4):
                di, dj = DIRS[k]
                # build straight cells in direction k starting at the neighbor
                cells = []
                ci, cj = i + di, j + dj
                v = 2
                while 0 <= ci < n and 0 <= cj < m and grid[ci][cj] == v:
                    cells.append((ci, cj))
                    v = 2 - v
                    ci += di
                    cj += dj
                # turn (clockwise, once) at each prefix cell
                di2, dj2 = DIRS[(k + 1) % 4]
                for t_idx in range(len(cells)):
                    L = t_idx + 1
                    pi, pj = cells[t_idx]
                    ci, cj = pi + di2, pj + dj2
                    v = 2 - grid[pi][pj]
                    while 0 <= ci < n and 0 <= cj < m and grid[ci][cj] == v:
                        L += 1
                        ci += di2
                        cj += dj2
                        v = 2 - v
                    best = max(best, 1 + L)
    return best


def run_tests():
    sol = Solution()
    with open("samples/samples.json") as f:
        samples = json.load(f)
    for ti, s in enumerate(samples):
        args = [json.loads(line) for line in s["input"].splitlines() if line.strip()]
        expected = json.loads(s["output"])
        got = sol.lenOfVDiagonal(*args)
        status = "OK" if got == expected else "FAIL"
        print(f"sample {ti}: {status} (got {got}, expected {expected})")
        assert got == expected

    # brute-force comparison on small random grids
    random.seed(42)
    for trial in range(300):
        n = random.randint(1, 7)
        m = random.randint(1, 7)
        grid = [[random.choice([0, 1, 2]) for _ in range(m)] for _ in range(n)]
        got = sol.lenOfVDiagonal(grid)
        exp = brute(grid)
        assert got == exp, f"mismatch trial {trial}: grid={grid} got={got} exp={exp}"
    print("brute-force: 300/300 random small grids match")

    # timing: random 500x500
    random.seed(1)
    big = [[random.choice([0, 1, 2]) for _ in range(500)] for _ in range(500)]
    t0 = time.perf_counter()
    r1 = sol.lenOfVDiagonal(big)
    t1 = time.perf_counter()
    print(f"random 500x500: result={r1}, time={t1 - t0:.3f}s")

    # timing: long-chain shaped grid
    # long-chain shaped grid: row parity alternates along every diagonal
    # direction ((1,1),(1,-1),(-1,-1),(-1,1) all change i by +/-1 each step)
    chain = [[(2 if i % 2 == 0 else 0) for j in range(500)] for i in range(500)]
    for i in range(25, 500, 50):
        chain[i][i] = 1
    t0 = time.perf_counter()
    r2 = sol.lenOfVDiagonal(chain)
    t1 = time.perf_counter()
    print(f"chain 500x500: result={r2}, time={t1 - t0:.3f}s")

    # sanity vs brute on a mid-size shaped grid
    small_chain = [[(2 if i % 2 == 0 else 0) for j in range(12)] for i in range(12)]
    small_chain[0][0] = 1
    small_chain[5][5] = 1
    assert sol.lenOfVDiagonal(small_chain) == brute(small_chain)
    print("mid-size shaped grid matches brute force")


if __name__ == "__main__":
    run_tests()