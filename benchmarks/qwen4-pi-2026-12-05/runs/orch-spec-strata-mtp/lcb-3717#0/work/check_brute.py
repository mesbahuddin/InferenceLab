import random
from solution import Solution

def brute(nums, x, k):
    n = len(nums)
    starts = list(range(n - x + 1))
    # cost of making window at s constant = sum |a - median|
    wc = []
    for s0 in starts:
        w = sorted(nums[s0:s0+x])
        med = w[x//2]
        wc.append(sum(abs(v - med) for v in w))
    best = [float('inf')]
    def rec(pos, remaining, cur):
        if remaining == 0:
            best[0] = min(best[0], cur)
            return
        if cur + 0 >= best[0]:
            pass
        # choose next window start from pos onward
        for i in range(pos, n - x + 1):
            if cur + wc[i] < best[0]:
                rec(i + x, remaining - 1, cur + wc[i])
    rec(0, k, 0)
    return best[0]

s = Solution()
random.seed(42)
count = 0
for trial in range(400):
    n = random.randint(2, 12)
    nums = [random.randint(-6, 6) for _ in range(n)]
    xs = [x for x in range(2, n + 1) if 2 * x <= n]  # ensure k>=1,x>=2 feasible
    if not xs:
        continue
    x = random.choice(xs)
    maxk = n // x
    k = random.randint(1, maxk)
    got = s.minOperations(nums, x, k)
    exp = brute(nums, x, k)
    count += 1
    if got != exp:
        print("MISMATCH:", nums, x, k, "got", got, "exp", exp)
        break
else:
    print(f"All {count} random small tests PASS")