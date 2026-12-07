from typing import List
from functools import lru_cache

CAP = 10**16  # > max k (10^15); counts are saturated at this cap

class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        total_odds = (n + 1) // 2
        total_evens = n // 2

        @lru_cache(maxsize=None)
        def count(o: int, e: int, last: int) -> int:
            # ways to arrange o odds and e evens; last: 0 = previous was odd,
            # 1 = previous was even, -1 = no previous
            if o == 0 and e == 0:
                return 1
            res = 0
            if o > 0 and last != 0:
                res += o * count(o - 1, e, 0)
            if e > 0 and last != 1:
                res += e * count(o, e - 1, 1)
            return min(CAP, res)

        total = count(total_odds, total_evens, -1)
        if k > total:
            return []

        odds = list(range(1, n + 1, 2))
        evens = list(range(2, n + 1, 2))
        result = []
        last = -1
        rem_odds = list(odds)
        rem_evens = list(evens)
        for _ in range(n):
            # remaining values in ascending order, as (value, is_odd)
            cands = [(v, True) for v in rem_odds] + [(v, False) for v in rem_evens]
            cands.sort()
            for v, is_odd in cands:
                if is_odd and last == 0:
                    continue
                if not is_odd and last == 1:
                    continue
                o = len(rem_odds)
                e = len(rem_evens)
                c = count(o - 1, e, 0) if is_odd else count(o, e - 1, 1)
                if k > c:
                    k -= c
                else:
                    if is_odd:
                        rem_odds.remove(v)
                        last = 0
                    else:
                        rem_evens.remove(v)
                        last = 1
                    result.append(v)
                    break
        return result
