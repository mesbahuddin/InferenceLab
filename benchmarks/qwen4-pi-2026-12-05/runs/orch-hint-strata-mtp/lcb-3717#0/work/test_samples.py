import json
from solution import Solution

with open("samples/samples.json") as f:
    samples = json.load(f)

s = Solution()
ok = 0
for t, case in enumerate(samples):
    args = [json.loads(line) for line in case["input"].strip().splitlines()]
    expected = json.loads(case["output"])
    got = s.minOperations(*args)
    status = "PASS" if got == expected else "FAIL"
    if got == expected:
        ok += 1
    print(f"sample {t}: {status} (got {got}, expected {expected})")
print(f"{ok}/{len(samples)} samples passed")