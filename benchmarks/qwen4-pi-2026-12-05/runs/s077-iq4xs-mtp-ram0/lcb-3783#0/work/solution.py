from typing import List
from math import factorial


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        odds = list(range(1, n + 1, 2))
        evens = list(range(2, n + 1, 2))
        a, b = len(odds), len(evens)
        fact = [factorial(i) for i in range(max(a, b) + 1)]

        # Total number of alternating permutations
        if a == b + 1:
            # n odd: only parity pattern O,E,O,...,O is possible
            total = fact[a] * fact[b]
        elif a == b:
            # n even: both patterns possible, equal counts
            total = 2 * fact[a] * fact[b]
        else:
            return []  # n = 0 (not in constraints), impossible otherwise

        if k > total:
            return []

        res = []
        forced = None  # parity the next element must have (None = free choice)
        while odds or evens:
            a, b = len(odds), len(evens)
            L = a + b

            # Gather candidates whose parity keeps the alternation feasible.
            # If next element is odd: remaining odds must fill ceil(L/2) slots.
            # If next element is even: remaining evens must fill ceil(L/2) slots.
            cands = []
            if (forced is None or forced == 1) and a == (L + 1) // 2 and b == L // 2:
                cnt = fact[a - 1] * fact[b]  # completions after choosing any odd
                cands.extend((v, cnt) for v in odds)
            if (forced is None or forced == 0) and b == (L + 1) // 2 and a == L // 2:
                cnt = fact[a] * fact[b - 1]  # completions after choosing any even
                cands.extend((v, cnt) for v in evens)

            cands.sort()
            for v, cnt in cands:
                if k <= cnt:
                    res.append(v)
                    k = (k - 1) % cnt + 1
                    if v & 1:
                        odds.remove(v)
                    else:
                        evens.remove(v)
                    forced = 1 - (v & 1)
                    break
                k -= cnt
            else:
                return []  # should not happen when k <= total

        return res