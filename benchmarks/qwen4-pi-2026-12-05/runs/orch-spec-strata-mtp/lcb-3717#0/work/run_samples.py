import json, sys
from solution import Solution

s = Solution()
data = json.load(open("samples/samples.json"))
ok = True
for t, case in enumerate(data):
    args = [json.loads(line) for line in case["input"].splitlines()]
    got = s.minOperations(*args)
    exp = json.loads(case["output"])
    status = "PASS" if got == exp else "FAIL"
    if got != exp: ok = False
    print(f"Test {t+1}: {status} got={got} expected={exp}")
sys.exit(0 if ok else 1)