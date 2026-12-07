import time

from solution import Solution


def timeit(label, nums, queries):
    s = Solution()
    t0 = time.perf_counter()
    res = s.minZeroArray(nums, queries)
    dt = time.perf_counter() - t0
    print(f"{label}: result={res}, time={dt:.6f}s")
    return res


if __name__ == "__main__":
    # worst case feasible: answer found late
    nums = [1000] * 10
    queries = [[0, 9, 1]] * 1000  # never enough -> -1 path
    timeit("n=10 all 1000, 1000 full-range val=1 (expect -1)", nums, queries)

    # answer -1 via infeasible subset sums (only val=3, target=1000 not divisible... 1000 not divisible by 3)
    nums2 = [1000] * 10
    queries2 = [[0, 9, 3]] * 1000
    timeit("n=10 all 1000, 1000 full-range val=3 (expect -1)", nums2, queries2)

    # feasible with mixed values, answer near m
    nums3 = [999] * 10
    queries3 = [[0, 9, 1]] * 500 + [[0, 9, 3]] * 333  # 500 + 3*333 = 1499 >= 999
    timeit("mixed vals feasible", nums3, queries3)

    # maximum work for ok(): each index has queries that don't cover many -> still n*m work
    nums4 = [1000] * 10
    queries4 = [[i, i, 1] for i in range(10) for _ in range(100)]  # 1000 queries, each covers 1 idx
    timeit("1000 point queries val=1 (expect -1)", nums4, queries4)