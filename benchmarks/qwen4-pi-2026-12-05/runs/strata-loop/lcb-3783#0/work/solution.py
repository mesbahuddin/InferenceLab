from math import factorial
from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        # An alternating permutation strictly alternates parity.
        # With `a` odds and `b` evens remaining, a completion exists iff
        # |a - b| <= 1, and the number of completions is a! * b!.
        odds = list(range(1, n + 1, 2))
        evens = list(range(2, n + 1, 2))
        a, b = len(odds), len(evens)

        # Precompute factorials up to n/2 + 1.
        fact = [1] * (n // 2 + 2)
        for i in range(1, len(fact)):
            fact[i] = fact[i - 1] * i

        res = []
        prev_parity = None  # parity of the previously placed element

        while len(res) < n:
            # Candidate next values: parity must differ from previous element.
            if prev_parity is None:
                cands = sorted(odds + evens)
            elif prev_parity == 1:
                cands = evens
            else:
                cands = odds

            chosen = None
            for c in cands:
                is_odd = c & 1
                na, nb = a - is_odd, b - (1 - is_odd)
                if abs(na - nb) > 1:
                    continue
                cnt = fact[na] * fact[nb]
                if k <= cnt:
                    chosen = c
                    a, b = na, nb
                    break
                k -= cnt

            if chosen is None:
                return []
            res.append(chosen)
            prev_parity = chosen & 1
            # Remove chosen from its list (O(1) since lists are ordered).
            if prev_parity == 1:
                odds.remove(chosen)
            else:
                evens.remove(chosen)

        return res