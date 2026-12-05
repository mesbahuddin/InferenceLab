from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        CAP = 2 * 10**18
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = min(fact[i - 1] * i, CAP)

        def count(o: int, e: int, next_parity: int) -> int:
            # Number of ways to complete an alternating sequence whose next
            # position requires parity `next_parity` (1=odd, 0=even), given
            # `o` odd and `e` even numbers still available.
            tot = o + e
            if next_parity == 1:
                req_o, req_e = (tot + 1) // 2, tot // 2
            else:
                req_o, req_e = tot // 2, (tot + 1) // 2
            if req_o != o or req_e != e:
                return 0
            return min(fact[o] * fact[e], CAP)

        o, e = (n + 1) // 2, n // 2

        # Total number of alternating permutations.
        if abs(o - e) > 1:
            total = 0
        elif o == e:
            total = 2 * fact[o] * fact[e]
        else:
            total = fact[o] * fact[e]
        if total < k:
            return []

        avail = list(range(1, n + 1))
        rem_o, rem_e = o, e
        parity = None  # required parity at current position; unknown at pos 0
        result = []
        for _ in range(n):
            for idx, c in enumerate(avail):
                if parity is not None and (c & 1) != parity:
                    continue
                p = c & 1
                no, ne = rem_o - p, rem_e - (1 - p)
                cnt = count(no, ne, 1 - p)
                if cnt < k:
                    k -= cnt
                else:
                    result.append(c)
                    avail.pop(idx)
                    rem_o, rem_e = no, ne
                    parity = 1 - p
                    break
            else:
                return []
        return result