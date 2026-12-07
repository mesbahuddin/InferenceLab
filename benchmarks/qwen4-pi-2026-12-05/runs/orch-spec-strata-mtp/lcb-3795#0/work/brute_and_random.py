import itertools
import random

from solution import Solution


def brute(nums, queries):
    """Reference: try every k in increasing order; for each k do exhaustive
    per-index subset choices over the first k queries (feasible since n<=10, k small)."""
    n = len(nums)
    for k in range(len(queries) + 1):
        if k == 0:
            if all(x == 0 for x in nums):
                return 0
            continue
        # per index, decide subset of covering queries whose vals sum to nums[i]
        feasible = True
        for i in range(n):
            covering = [queries[j][2] for j in range(k) if queries[j][0] <= i <= queries[j][1]]
            found = False
            # DP over subset sums
            reach = {0}
            for v in covering:
                reach |= {r + v for r in reach}
                if len(reach) > 2000:
                    break
            if nums[i] in reach:
                found = True
            if not found:
                feasible = False
                break
        if feasible:
            return k
    return -1


def main():
    s = Solution()
    random.seed(42)
    cases = 0
    fails = 0

    # small exhaustive-ish random tests
    for _ in range(400):
        n = random.randint(1, 4)
        nums = [random.randint(0, 12) for _ in range(n)]
        m = random.randint(0, 6)
        queries = []
        for _ in range(m):
            l = random.randint(0, n - 1)
            r = random.randint(l, n - 1)
            v = random.randint(1, 5)
            queries.append([l, r, v])
        exp = brute(nums, queries)
        got = s.minZeroArray(nums, queries)
        cases += 1
        if exp != got:
            fails += 1
            print(f"MISMATCH: nums={nums} queries={queries} expected={exp} got={got}")

    print(f"Random tests: {cases - fails}/{cases} passed")


if __name__ == "__main__":
    main()