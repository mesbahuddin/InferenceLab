from typing import List
from math import factorial


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # Alternating permutation: parities of adjacent elements must differ,
        # i.e. odd/even strictly alternate.
        #
        # With O = ceil(n/2) odds and E = floor(n/2) evens available, after
        # choosing a value of parity p, the remaining sequence is forced to
        # alternate starting with the opposite parity. The number of
        # completions is o! * e! if the forced pattern fits the remaining
        # counts, else 0.
        odds = (n + 1) // 2
        evens = n // 2
        fact = [factorial(i) for i in range(n + 1)]

        used = bytearray(n + 1)
        used_o = used_e = 0
        prev = 0  # 0 = none yet, otherwise value of previous element
        res = []

        for pos in range(n):
            # First position: any value ascending. Afterwards: only the
            # parity opposite to the previous element is allowed.
            if pos == 0:
                vals = range(1, n + 1)
            elif prev & 1:
                vals = range(2, n + 1, 2)
            else:
                vals = range(1, n + 1, 2)

            for v in vals:
                if used[v]:
                    continue
                if v & 1:  # odd chosen; next must be even
                    o = odds - used_o - 1
                    e = evens - used_e
                    ok = (e == o) or (e == o + 1)
                else:  # even chosen; next must be odd
                    o = odds - used_o
                    e = evens - used_e - 1
                    ok = (o == e) or (o == e + 1)
                c = fact[o] * fact[e] if ok else 0
                if k > c:
                    k -= c
                    continue
                used[v] = 1
                if v & 1:
                    used_o += 1
                else:
                    used_e += 1
                res.append(v)
                prev = v
                break
            else:
                return []
        return res