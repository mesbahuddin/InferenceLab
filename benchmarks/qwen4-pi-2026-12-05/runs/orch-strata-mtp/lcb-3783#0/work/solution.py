from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        fact = [1] * (n + 1)
        for i in range(1, n + 1):
            fact[i] = fact[i - 1] * i

        total_odd = (n + 1) // 2
        total_even = n // 2

        def count(o: int, e: int, p: int) -> int:
            if o == 0 and e == 0:
                return 1
            if p == 1:
                if o == e or o == e + 1:
                    return fact[o] * fact[e]
                return 0
            else:
                if e == o or e == o + 1:
                    return fact[o] * fact[e]
                return 0

        unused = list(range(1, n + 1))
        result = []
        for pos in range(n):
            picked = False
            for i in range(len(unused)):
                x = unused[i]
                if result and (x % 2) == (result[-1] % 2):
                    continue
                o = total_odd - sum(1 for v in result if v % 2 == 1)
                e = total_even - sum(1 for v in result if v % 2 == 0)
                if x % 2 == 1:
                    o -= 1
                else:
                    e -= 1
                c = count(o, e, 1 - (x % 2))
                if c == 0:
                    continue
                if k <= c:
                    result.append(x)
                    unused.pop(i)
                    picked = True
                    break
                k -= c
            if not picked:
                return []
        return result