import random
from itertools import combinations
from solution import Solution


def brute(nums, x, k):
    # all ways to pick k non-overlapping windows of size x; cost = sum of median costs
    n = len(nums)
    wins = []
    for st in range(n - x + 1):
        w = sorted(nums[st:st + x])
        med = w[(x - 1) // 2]
        wins.append((st, sum(abs(v - med) for v in w)))
    best = float("inf")
    for combo in combinations(range(len(wins)), k):
        ok = True
        for a, b in zip(combo, combo[1:]):
            if wins[a][0] + x > wins[b][0]:
                ok = False
                break
        if ok:
            best = min(best, sum(wins[c][1] for c in combo))
    return best


def run_group(s, gen, trials):
    cases = 0
    for trial in range(trials):
        n = random.randint(2, 14)
        nums = gen(n)
        choices = list(range(2, n + 1))  # k>=1 with k*x<=n possible
        x = random.choice(choices)
        kmax = n // x
        k = random.randint(1, kmax)
        got = s.minOperations(nums, x, k)
        exp = brute(nums, x, k)
        cases += 1
        if got != exp:
            print(f"MISMATCH: nums={nums} x={x} k={k} got={got} exp={exp}")
            return None
    return cases


def main():
    random.seed(42)
    s = Solution()
    total = 0

    # explicit regression example: large values near +10^6 (Fenwick descent bug)
    got = s.minOperations([1000000, 1000000], 2, 1)
    if got != 0:
        print(f"MISMATCH: nums=[1000000,1000000] x=2 k=1 got={got} exp=0")
        return
    total += 1

    # small values
    small = run_group(s, lambda n: [random.randint(-10, 10) for _ in range(n)], 60)
    if small is None:
        return
    total += small

    # full range [-10^6, 10^6]
    full = run_group(s, lambda n: [random.randint(-10**6, 10**6) for _ in range(n)], 60)
    if full is None:
        return
    total += full

    # clustered near +10^6
    near_pos = run_group(
        s, lambda n: [10**6 - random.randint(0, 5) for _ in range(n)], 60)
    if near_pos is None:
        return
    total += near_pos

    # clustered near -10^6
    near_neg = run_group(
        s, lambda n: [-10**6 + random.randint(0, 5) for _ in range(n)], 60)
    if near_neg is None:
        return
    total += near_neg

    print(f"brute-force check: {total} random cases all match")


if __name__ == "__main__":
    main()