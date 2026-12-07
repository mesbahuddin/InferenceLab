import json
import random
import time

from solution import Solution


def main():
    with open("samples/samples.json") as f:
        samples = json.load(f)

    sol = Solution()
    all_pass = True
    for idx, case in enumerate(samples):
        args = [json.loads(line) for line in case["input"].splitlines() if line.strip()]
        expected = json.loads(case["output"])
        result = sol.minZeroArray(*args)
        ok = result == expected
        all_pass = all_pass and ok
        print(f"Test {idx + 1}: {'PASS' if ok else 'FAIL'} "
              f"(expected {expected}, got {result})")

    # Timing test: nums of length 10 all 1000, 1000 random queries l=0 r=9 val 1..10
    nums = [1000] * 10
    queries = [[0, 9, random.randint(1, 10)] for _ in range(1000)]
    start = time.perf_counter()
    result = sol.minZeroArray(nums, queries)
    elapsed = time.perf_counter() - start
    print(f"Timing test (10x1000 nums, 1000 queries): result={result}, elapsed={elapsed:.6f}s")

    print("ALL PASS" if all_pass else "SOME TESTS FAILED")


if __name__ == "__main__":
    main()
