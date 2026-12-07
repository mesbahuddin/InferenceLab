import json
from solution import Solution

with open("samples/samples.json") as f:
    samples = json.load(f)

sol = Solution()
passed = 0
for idx, t in enumerate(samples):
    args = [json.loads(line) for line in t["input"].strip().split("\n")]
    expected = json.loads(t["output"])
    result = sol.numberOfComponents(*args)
    ok = result == expected
    passed += ok
    print(f"Test {idx + 1}: {'PASS' if ok else 'FAIL'} (got {result}, expected {expected})")

print(f"\n{passed}/{len(samples)} tests passed")