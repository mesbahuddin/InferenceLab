from typing import List
from math import factorial


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # total odd / even value counts
        odd_vals = (n + 1) // 2
        even_vals = n // 2

        # total number of alternating permutations (parity pattern starting with odd,
        # plus one starting with even which is only possible when n is even)
        total = factorial(odd_vals) * factorial(even_vals)
        if n % 2 == 0:
            total += factorial(odd_vals) * factorial(even_vals)
        if k > total:
            return []

        used = [False] * (n + 1)
        result = []
        # track counts of used odd/even values
        used_odd = used_even = 0

        for pos in range(n):
            # required parity at this position
            if pos == 0:
                required = None  # either parity allowed
            else:
                required = 1 - (result[pos - 1] & 1)
            placed = False
            for v in range(1, n + 1):
                if used[v]:
                    continue
                if required is not None and (v & 1) != required:
                    continue
                # count completions after placing v
                rem_odd = odd_vals - used_odd - (1 if v % 2 == 1 else 0)
                rem_even = even_vals - used_even - (1 if v % 2 == 0 else 0)
                # remaining slots: pos+1 .. n-1, parities alternate from v's parity
                slots_left = n - pos - 1
                # remaining odd slots
                # if v is odd: positions pos+1.. alternate E,O,E,...
                # compute count of odd slots among remaining positions
                # parity of slot j (relative to v at pos): v_parity ^ ((j - pos) % 2)
                # number of odd slots = sum
                # simpler: iterate
                odd_slots = 0
                for j in range(pos + 1, n):
                    # parity(j)
                    p = v & 1
                    # alternate from pos (v) onward; at pos+1 required != v parity
                    # parity at j = v_parity ^ ((j - pos) & 1)
                    if (v & 1) ^ ((j - pos) & 1) == 1:
                        odd_slots += 1
                # sanity: should equal rem_odd
                if odd_slots != rem_odd:
                    # inconsistent; treat as zero completions
                    count = 0
                else:
                    count = factorial(rem_odd) * factorial(rem_even)
                if k > count:
                    k -= count
                    continue
                # place v
                result.append(v)
                used[v] = True
                if v % 2 == 1:
                    used_odd += 1
                else:
                    used_even += 1
                placed = True
                break
            if not placed:
                return []
        return result
