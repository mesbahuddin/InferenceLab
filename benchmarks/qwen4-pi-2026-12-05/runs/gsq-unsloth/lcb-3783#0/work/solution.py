from typing import List


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        CAP = 2 * 10**15  # k <= 1e15, so capping here keeps comparisons exact

        total_odd = (n + 1) // 2
        total_even = n // 2

        def fall(c, r):
            # c * (c-1) * ... * (c-r+1), capped at CAP
            if r < 0 or r > c:
                return 0
            res = 1
            for i in range(r):
                res *= (c - i)
                if res >= CAP:
                    return CAP
            return res

        def count(o, e, need_odd):
            # number of completions given o odds and e evens left,
            # and the parity required for the next position
            L = o + e
            if L == 0:
                return 1
            if need_odd:
                a, b = (L + 1) // 2, L // 2
            else:
                a, b = L // 2, (L + 1) // 2
            if a > o or b > e:
                return 0
            res = fall(o, a) * fall(e, b)
            return min(res, CAP)

        res = []
        rem_odd, rem_even = total_odd, total_even
        used = [False] * (n + 1)

        for i in range(n):
            if i == 0:
                # determine which parities can start
                if total_odd > total_even:
                    start_parity = 1  # odd must come first (n odd)
                elif total_even > total_odd:
                    start_parity = 0
                else:
                    start_parity = -1  # both allowed
            else:
                start_parity = 1 - res[-1] % 2  # must flip previous parity

            placed = False
            for v in range(1, n + 1):
                if used[v]:
                    continue
                p = v % 2
                if start_parity != -1 and p != start_parity:
                    continue
                # check parity still has available values
                if p == 1:
                    if rem_odd == 0:
                        continue
                    rem_odd -= 1
                else:
                    if rem_even == 0:
                        continue
                    rem_even -= 1

                cnt = count(rem_odd, rem_even, 1 - p)
                if cnt >= CAP:
                    cnt = CAP
                if k > cnt:
                    k -= cnt
                    # undo
                    if p == 1:
                        rem_odd += 1
                    else:
                        rem_even += 1
                    continue
                # place v
                used[v] = True
                res.append(v)
                placed = True
                break
            if not placed:
                return []
        return res