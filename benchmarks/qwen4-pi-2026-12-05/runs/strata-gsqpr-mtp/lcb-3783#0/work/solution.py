from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # An alternating permutation requires adjacent elements to have
        # different parity. So the parity pattern is fully determined by the
        # parity of the first element, and then alternates.
        #
        # Greedy construction: at each position try candidates in increasing
        # order; count how many valid completions exist for each candidate and
        # decide whether the k-th permutation lies in that branch.
        #
        # Completion count: if after placing an element with parity p there are
        # L2 remaining slots requiring a fixed alternating parity pattern, then
        # the number of odd slots / even slots is known. Every remaining odd
        # number must go to an odd slot and every even to an even slot, so the
        # count is (odd_rem)! * (even_rem)! provided the numbers of remaining
        # odds/evens match the slot counts; otherwise 0 completions.

        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = fact[i - 1] * i

        used = [False] * (n + 1)
        odd_rem = (n + 1) // 2  # count of odd numbers in 1..n
        even_rem = n // 2       # count of even numbers in 1..n
        res = []
        prev_parity = None      # parity (1=odd, 0=even) of previously placed element

        for pos in range(n):
            L = n - pos         # slots remaining including current
            found = False
            for x in range(1, n + 1):
                if used[x]:
                    continue
                p = x & 1
                if prev_parity is not None and p == prev_parity:
                    continue    # adjacent elements must differ in parity
                o2 = odd_rem - (1 if p == 1 else 0)
                e2 = even_rem - (1 if p == 0 else 0)
                # remaining slots after current, next required parity is 1-p
                L2 = L - 1
                r = 1 - p
                odd_slots = (L2 + 1) // 2 if r == 1 else L2 // 2
                even_slots = L2 - odd_slots
                if o2 == odd_slots and e2 == even_slots:
                    cnt = fact[o2] * fact[e2]
                    if k > cnt:
                        k -= cnt
                    else:
                        used[x] = True
                        res.append(x)
                        if p == 1:
                            odd_rem -= 1
                        else:
                            even_rem -= 1
                        prev_parity = p
                        found = True
                        break
            if not found:
                return []
        return res