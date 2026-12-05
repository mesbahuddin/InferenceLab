from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = fact[i - 1] * i

        def count_completions(ro: int, re: int, start_parity: int) -> int:
            L = ro + re
            if start_parity == 1:  # odd-first
                if ro == (L + 1) // 2 and re == L // 2:
                    return fact[ro] * fact[re]
                return 0
            else:  # even-first
                if re == (L + 1) // 2 and ro == L // 2:
                    return fact[ro] * fact[re]
                return 0

        rem_odd0 = (n + 1) // 2
        rem_even0 = n // 2
        total = count_completions(rem_odd0, rem_even0, 1) + count_completions(rem_odd0, rem_even0, 0)
        if k < 1 or k > total:
            return []

        used = [False] * (n + 1)
        result = []
        rem_odd, rem_even = rem_odd0, rem_even0
        prev_parity = None

        for pos in range(n):
            found = False
            for x in range(1, n + 1):
                if used[x]:
                    continue
                par = x % 2
                if pos > 0 and par == prev_parity:
                    continue
                ro = rem_odd - (1 if par == 1 else 0)
                re = rem_even - (1 if par == 0 else 0)
                cnt = count_completions(ro, re, 1 - par)
                if k <= cnt:
                    used[x] = True
                    result.append(x)
                    rem_odd, rem_even = ro, re
                    prev_parity = par
                    found = True
                    break
                k -= cnt
            if not found:
                return []
        return result
