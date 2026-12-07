import json

from solution import Solution


def main():
    with open("samples/samples.json") as f:
        tests = json.load(f)
    s = Solution()
    passed = 0
    for idx, t in enumerate(tests):
        args = [json.loads(line) for line in t["input"].strip().split("\n")]
        expected = json.loads(t["output"])
        got = s.minZeroArray(*args)
        status = "PASS" if got == expected else "FAIL"
        if got == expected:
            passed += 1
        print(f"Test {idx}: {status} (args={args}, expected={expected}, got={got})")
    print(f"\nSamples: {passed}/{len(tests)} passed")


if __name__ == "__main__":
    main()