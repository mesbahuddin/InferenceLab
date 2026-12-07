from typing import List

class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # A valid permutation strictly alternates parity (O,E,O,E... or E,O,E,O...).
        # Greedily pick each position: count completions of a prefix and use
        # combinatorics (remaining odds! * remaining evens!) to decide.
        CAP = 10**16  # larger than max k (1e15); cap counts to avoid huge numbers
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = min(fact[i - 1] * i, CAP)

        total_odd = (n + 1) // 2
        total_even = n // 2

        # Total number of alternating permutations.
        if n % 2 == 0:
            total = min(2 * fact[n // 2] * fact[n // 2], CAP)
        else:
            total = min(fact[total_odd] * fact[total_even], CAP)
        if k > total:
            return []

        used = [False] * (n + 1)
        res: List[int] = []
        used_o = used_e = 0

        for i in range(n):
            req = 1 - res[-1] % 2 if res else -1  # required parity (opposite of last)
            for v in range(1, n + 1):
                if used[v] or (req != -1 and v % 2 != req):
                    continue
                p = v % 2
                m = n - i - 1               # remaining positions
                next_p = 1 - p              # parity required after choosing v
                slots_o = (m + 1) // 2 if next_p == 1 else m // 2
                slots_e = m - slots_o
                r_o = total_odd - used_o - (1 if p == 1 else 0)
                r_e = total_even - used_e - (1 if p == 0 else 0)
                if r_o != slots_o or r_e != slots_e:
                    continue
                c = min(fact[r_o] * fact[r_e], CAP)
                if c >= k:
                    used[v] = True
                    used_o += 1 if p == 1 else 0
                    used_e += 1 if p == 0 else 0
                    res.append(v)
                    break
                k -= c

        return res