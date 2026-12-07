import json
import sys

sys.path.insert(0, "..")
from solution import Solution

with open("../samples/samples.json") as f:
    samples = json.load(f)

sol = Solution()
ok = 0
for k, s in enumerate(samples):
    args = [json.loads(line) for line in s["input"].strip().splitlines()]
    expected = json.loads(s["output"])
    got = sol.lenOfVDiagonal(*args)
    status = "PASS" if got == expected else "FAIL"
    ok += got == expected
    print(f"Sample {k}: {status} (expected {expected}, got {got})")
print(f"{ok}/{len(samples)} samples passed")