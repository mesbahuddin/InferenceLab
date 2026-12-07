import itertools
import json
import random
import sys

from solution import Solution


def brute(nums, queries):
    """Exponential brute force: for each k, index i is zeroable iff nums[i]
    equals a subset sum of the vals of the first k queries covering i."""
    m = len(queries)
    for k in range(0, m + 1):
        ok = True
        for i in range(len(nums)):
            if nums[i] == 0:
                continue
            vals = [q[2] for q in queries[:k] if q[0] <= i <= q[1]]
            if not any(sum(c) == nums[i] for r in range(len(vals) + 1)
                       for c in itertools.combinations(vals, r)):
                ok = False
                break
        if ok:
            return k
    return -1


def main():
    sol = Solution()
    all_pass = True

    # 1) All samples from samples/samples.json
    data = json.load(open("samples/samples.json"))
    for i, t in enumerate(data):
        args = [json.loads(line) for line in t["input"].strip().splitlines()]
        expected = json.loads(t["output"])
        got = sol.minZeroArray(*args)
        status = "PASS" if got == expected else "FAIL"
        if got != expected:
            all_pass = False
        print(f"Sample {i}: {status} (expected {expected}, got {got})")

    # 2) Special cases
    special = [
        ([2], [[0, 0, 3]], -1),                      # coverage check bug case 1
        ([3], [[0, 0, 2], [0, 0, 2]], -1),           # coverage check bug case 2
        ([0, 0, 0], [[0, 0, 1]], 0),                 # all zeros -> 0
        ([0], [], 0),                                # (edge) single zero
    ]
    for j, (nums, queries, expected) in enumerate(special):
        got = sol.minZeroArray(nums, queries)
        status = "PASS" if got == expected else "FAIL"
        if got != expected:
            all_pass = False
        print(f"Special {j}: {status} (expected {expected}, got {got}) nums={nums} queries={queries}")

    # 3) Cross-check against exponential brute force on random tiny inputs
    random.seed(123)
    fails = 0
    trials = 2000
    for _ in range(trials):
        n = random.randint(1, 4)
        nums = [random.randint(0, 8) for _ in range(n)]
        q = random.randint(0, 8)
        queries = []
        for _ in range(q):
            l = random.randint(0, n - 1)
            r = random.randint(l, n - 1)
            val = random.randint(1, 5)
            queries.append([l, r, val])
        a = sol.minZeroArray(nums, queries)
        b = brute(nums, queries)
        if a != b:
            fails += 1
            all_pass = False
            print(f"FAIL random: nums={nums} queries={queries} got={a} brute={b}")
    print(f"Random cross-check done ({trials} cases, {fails} mismatches).")

    # 4) Perf sanity check within stated constraints (n<=10, q<=1000)
    import time
    nums_big = [1000] * 10
    queries_big = [[0, 9, 10]] * 1000
    t0 = time.time()
    r = sol.minZeroArray(nums_big, queries_big)
    dt = time.time() - t0
    print(f"Perf check: n=10, q=1000 -> {r} in {dt:.3f}s")

    print("ALL PASS" if all_pass else "SOME FAILED")
    sys.exit(0 if all_pass else 1)


main()