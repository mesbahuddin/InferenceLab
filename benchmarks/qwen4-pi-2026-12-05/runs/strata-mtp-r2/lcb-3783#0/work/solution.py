from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # Odd/even counts among 1..n
        O = (n + 1) // 2
        E = n // 2
        # A strictly alternating arrangement of odds/evens is only possible
        # when their counts differ by at most 1.
        if abs(O - E) > 1:
            return []

        # Factorials capped at k's max value + 1 (k <= 1e15), so counts can
        # never overflow and comparisons stay cheap.
        CAP = 10**15 + 1
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = min(fact[i - 1] * i, CAP)

        used = [False] * (n + 1)
        res = []
        remaining_o, remaining_e = O, E
        parity = -1  # required parity of the current position (-1 = free)

        for i in range(n):
            found = False
            for val in range(1, n + 1):
                if used[val]:
                    continue
                p = val & 1
                if parity != -1 and p != parity:
                    continue
                # Tentatively take `val`; the remaining positions must then
                # alternate strictly starting with parity p ^ 1, so the number
                # of odd/even slots needed is forced.
                o2 = remaining_o - p
                e2 = remaining_e - (1 - p)
                L2 = n - i - 1
                np = p ^ 1
                need_o = (L2 + 1) // 2 if np == 1 else L2 // 2
                if o2 != need_o:
                    continue
                if e2 != L2 - need_o:
                    continue
                # Any odd number can fill any odd slot and vice versa,
                # so completions = o2! * e2! (capped).
                cnt = fact[o2] * fact[e2]
                if cnt > CAP:
                    cnt = CAP
                if k <= cnt:
                    used[val] = True
                    res.append(val)
                    remaining_o, remaining_e = o2, e2
                    parity = np
                    found = True
                    break
                k -= cnt
            if not found:
                return []
        return res