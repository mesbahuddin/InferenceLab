from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = fact[i - 1] * i

        total_odd = (n + 1) // 2
        total_even = n // 2

        used = [False] * (n + 1)
        prefix = []
        used_odd = 0
        used_even = 0
        pattern_odd = None  # True if permutation starts with odd, False if starts with even

        for i in range(n):
            chosen = -1
            for v in range(1, n + 1):
                if used[v]:
                    continue
                odd_val = (v % 2 == 1)
                if i == 0:
                    p = odd_val
                else:
                    # required parity at this position
                    req_odd = (pattern_odd if i % 2 == 0 else not pattern_odd)
                    if odd_val != req_odd:
                        continue
                    p = pattern_odd

                # remaining counts after placing v
                rem_odds = total_odd - used_odd - (1 if odd_val else 0)
                rem_evens = total_even - used_even - (0 if odd_val else 1)

                # remaining slots in the pattern
                if p:
                    total_odd_slots = (n + 1) // 2
                else:
                    total_odd_slots = n // 2
                total_even_slots = n - total_odd_slots
                rem_odd_slots = total_odd_slots - used_odd - (1 if odd_val else 0)
                rem_even_slots = total_even_slots - used_even - (0 if odd_val else 1)

                if rem_odds != rem_odd_slots or rem_evens != rem_even_slots:
                    count = 0
                else:
                    count = fact[rem_odds] * fact[rem_evens]

                if k <= count:
                    chosen = v
                    pattern_odd = p
                    break
                else:
                    k -= count

            if chosen == -1:
                return []

            v = chosen
            used[v] = True
            if v % 2 == 1:
                used_odd += 1
            else:
                used_even += 1
            prefix.append(v)

        return prefix
