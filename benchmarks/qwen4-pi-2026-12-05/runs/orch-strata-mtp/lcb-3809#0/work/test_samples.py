import json
from solution import Solution


def main():
    with open("samples/samples.json") as f:
        tests = json.load(f)

    passed = 0
    for idx, test in enumerate(tests):
        args = [json.loads(line) for line in test["input"].splitlines() if line.strip()]
        expected = json.loads(test["output"])
        result = Solution().numberOfComponents(*args)
        ok = result == expected
        passed += ok
        print(f"Test {idx + 1}: {'PASS' if ok else 'FAIL'} "
              f"(expected {expected}, got {result})")

    print(f"{passed}/{len(tests)} passed")


if __name__ == "__main__":
    main()