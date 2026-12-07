import json
from solution import Solution

sol = Solution()
tests = json.load(open('samples/samples.json', encoding='utf-8'))
ok = 0
for t in tests:
    args = [json.loads(line) for line in t['input'].strip().splitlines()]
    expected = json.loads(t['output'])
    got = sol.maxActiveSectionsAfterTrade(*args)
    status = 'PASS' if got == expected else 'FAIL'
    if got == expected:
        ok += 1
    print(f'{status}: input={args} expected={expected} got={got}')
print(f'{ok}/{len(tests)} samples passed')
assert ok == len(tests)