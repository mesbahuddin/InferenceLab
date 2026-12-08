from typing import List
from math import factorial


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        o = (n + 1) // 2  # count of odd numbers in 1..n
        e = n // 2        # count of even numbers in 1..n

        # Total number of alternating permutations:
        # - n odd: must start with odd (pattern O E O ... O): o! * e!
        # - n even: may start with either parity: 2 * o! * e!
        total = factorial(o) * factorial(e) * (1 if n % 2 else 2)
        if total < k:
            return []

        CAP = 2 * 10**18  # k <= 1e15, so capping counts is safe
        used = [False] * (n + 1)
        avail_o, avail_e = o, e
        prev = 0  # 0: no previous, else parity+1 of previous element
        res = []

        for i in range(n):
            m = n - i - 1  # positions remaining after this one
            for v in range(1, n + 1):
                if used[v]:
                    continue
                p = v & 1  # 1 odd, 0 even
                if prev and p == prev - 1:
                    continue  # adjacent same parity -> invalid
                # remaining positions must alternate starting with opposite
                # parity of v; required odd/even counts are then fixed
                if p == 1:
                    req_o, req_e = m // 2, (m + 1) // 2
                else:
                    req_o, req_e = (m + 1) // 2, m // 2
                ao = avail_o - (1 if p == 1 else 0)
                ae = avail_e - (1 if p == 0 else 0)
                if ao != req_o or ae != req_e:
                    continue
                ways = min(factorial(req_o) * factorial(req_e), CAP)
                if ways < k:
                    k -= ways
                else:
                    used[v] = True
                    avail_o, avail_e = ao, ae
                    prev = p + 1
                    res.append(v)
                    break
        return res