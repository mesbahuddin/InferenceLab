from functools import lru_cache
from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # k <= 1e15, so counts can be capped far above that safely.
        CAP = 4 * 10**15

        # Number of ways to complete an alternating arrangement when `o` odd
        # and `e` even numbers are still available and the next element must
        # have parity `need_odd` (True) or even parity (False).
        @lru_cache(maxsize=None)
        def count(o: int, e: int, need_odd: bool) -> int:
            if o == 0 and e == 0:
                return 1
            if need_odd:
                if o == 0:
                    return 0
                return min(CAP, o * count(o - 1, e, False))
            if e == 0:
                return 0
            return min(CAP, e * count(o, e - 1, True))

        O = (n + 1) // 2  # count of odd numbers in 1..n
        E = n // 2        # count of even numbers in 1..n

        if k > count(O, E, True) + count(O, E, False):
            return []

        used = [False] * (n + 1)
        odd_left, even_left = O, E
        res = []
        need = -1  # -1: any parity allowed (first position)

        for _ in range(n):
            for x in range(1, n + 1):
                if used[x]:
                    continue
                p = x & 1
                if need != -1 and p != need:
                    continue
                if p:
                    c = count(odd_left - 1, even_left, False)
                else:
                    c = count(odd_left, even_left - 1, True)
                if k <= c:
                    used[x] = True
                    res.append(x)
                    if p:
                        odd_left -= 1
                    else:
                        even_left -= 1
                    need = 1 - p
                    break
                k -= c
        return res