import random
import itertools
from solution import Solution


def brute(s: str) -> int:
    # Try every valid trade explicitly on the augmented string t = '1' + s + '1'.
    t = '1' + s + '1'
    best = s.count('1')  # no trade

    def blocks_with(s_str, ch):
        # all (start, length) of maximal runs of char ch
        res = []
        i = 0
        n = len(s_str)
        while i < n:
            if s_str[i] == ch:
                j = i
                while j < n and s_str[j] == ch:
                    j += 1
                res.append((i, j - i))
                i = j
            else:
                i += 1
        return res

    # step 1: pick a 1-block surrounded by '0's in t (not touching ends)
    for st, ln in blocks_with(t, '1'):
        if st == 0 or st + ln == len(t):
            continue  # touches an end -> not surrounded by 0s in t
        if t[st - 1] != '0' or t[st + ln] != '0':
            continue
        after = t[:st] + '0' * ln + t[st + ln:]
        # step 2: pick a 0-block surrounded by '1's in `after`
        for st2, ln2 in blocks_with(after, '0'):
            if st2 == 0 or st2 + ln2 == len(after):
                continue
            if after[st2 - 1] != '1' or after[st2 + ln2] != '1':
                continue
            final = after[:st2] + '1' * ln2 + after[st2 + ln2:]
            # count active sections excluding the two augmented '1's
            inner = final[1:-1]
            best = max(best, inner.count('1'))
    return best


sol = Solution()
random.seed(42)
cases = 0
for n in range(1, 13):
    for _ in range(400):  # a few thousand cases total
        s = ''.join(random.choice('01') for _ in range(n))
        exp = brute(s)
        got = sol.maxActiveSectionsAfterTrade(s)
        assert got == exp, f'MISMATCH s={s} expected={exp} got={got}'
        cases += 1
print(f'brute-force: {cases} random cases (n<=12) all passed')