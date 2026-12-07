import json
import random
import time

from solution import Solution


def main():
    with open("samples/samples.json") as f:
        samples = json.load(f)

    sol = Solution()
    passed = 0
    for idx, t in enumerate(samples):
        args = [json.loads(line) for line in t["input"].strip().split("\n")]
        expected = json.loads(t["output"])
        got = sol.numberOfComponents(*args)
        ok = got == expected
        passed += ok
        print(f"Sample {idx}: {'PASS' if ok else 'FAIL'} (got {got}, expected {expected})")
    print(f"{passed}/{len(samples)} samples passed")

    # Worst-case timing: n = 100 rows, m = 100 cols, k = 1 (edges everywhere)
    random.seed(42)
    props = [[random.randint(1, 100) for _ in range(100)] for _ in range(100)]
    start = time.perf_counter()
    sol.numberOfComponents(props, 1)
    print(f"n=100, m=100, k=1: {time.perf_counter() - start:.4f}s")

    # Worst-case with no edges: distinct rows, k = 100
    props2 = [[1 + i * 0 for _ in range(100)] for i in range(100)]
    props2 = [[i * 100 + j + 1 for j in range(100)] for i in range(100)]
    start = time.perf_counter()
    sol.numberOfComponents(props2, 100)
    print(f"n=100, m=100, k=100 (no edges): {time.perf_counter() - start:.4f}s")


if __name__ == "__main__":
    main()