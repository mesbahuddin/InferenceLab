import json
import random
import time

from solution import Solution


def brute_force(s: str) -> int:
    # t = '1' + s + '1'; find maximal 1-runs in t not touching the ends,
    # zero them out, then flip every maximal 0-run surrounded by 1s.
    t = '1' + s + '1'
    n = len(t)
    best = s.count('1')  # no trade

    def runs_of(ch, string):
        res = []
        i, m = 0, len(string)
        while i < m:
            if string[i] == ch:
                j = i
                while j < m and string[j] == ch:
                    j += 1
                res.append((i, j - i))
                i = j
            else:
                i += 1
        return res

    for start, length in runs_of('1', t):
        if start == 0 or start + length == n:
            continue  # touches the ends of t -> not tradable
        lst = list(t)
        for p in range(start, start + length):
            lst[p] = '0'
        t2 = ''.join(lst)
        for zstart, zlen in runs_of('0', t2):
            if zstart > 0 and zstart + zlen < len(t2):
                lst2 = list(t2)
                for p in range(zstart, zstart + zlen):
                    lst2[p] = '1'
                best = max(best, lst2.count('1') - 2)
    return best


def main():
    sol = Solution()

    with open('samples/samples.json') as f:
        samples = json.load(f)

    passed = 0
    failed = 0
    for idx, test in enumerate(samples):
        args = [json.loads(line) for line in test['input'].splitlines() if line.strip()]
        expected = json.loads(test['output'])
        actual = sol.maxActiveSectionsAfterTrade(*args)
        ok = actual == expected
        if ok:
            passed += 1
            print(f'Test {idx}: PASS (input={args[0]!r}, expected={expected}, got={actual})')
        else:
            failed += 1
            print(f'Test {idx}: FAIL (input={args[0]!r}, expected={expected}, got={actual})')
    print(f'\nSamples: {passed} passed, {failed} failed out of {passed + failed}')

    # Brute-force cross-check on random strings
    print('\nBrute-force cross-check:')
    bf_pass = 0
    bf_fail = 0
    for trial in range(2000):
        length = random.randint(1, 10)
        s = ''.join(random.choice('01') for _ in range(length))
        expected = brute_force(s)
        actual = sol.maxActiveSectionsAfterTrade(s)
        if expected == actual:
            bf_pass += 1
        else:
            bf_fail += 1
            print(f'  MISMATCH: s={s!r}, brute={expected}, solution={actual}')
    print(f'  {bf_pass} passed, {bf_fail} failed out of 2000 trials')

    # Timing on a large random string
    big = ''.join(random.choice('01') for _ in range(10**5))
    start = time.perf_counter()
    result = sol.maxActiveSectionsAfterTrade(big)
    elapsed = time.perf_counter() - start
    print(f'\nTiming: len=100000 result={result} time={elapsed * 1000:.3f} ms')


if __name__ == '__main__':
    main()
