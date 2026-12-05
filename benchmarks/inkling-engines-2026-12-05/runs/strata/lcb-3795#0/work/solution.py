from typing import List
from collections import deque


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        init = tuple(nums)
        if all(v == 0 for v in init):
            return 0
        zero = (0,) * n

        nq = len(queries)

        # For each position k, the set of indices covered by queries k..nq-1.
        future_cover = [set() for _ in range(nq + 1)]
        for i in range(nq - 1, -1, -1):
            l, r, _ = queries[i]
            s = set(future_cover[i + 1])
            for j in range(l, r + 1):
                s.add(j)
            future_cover[i] = s

        # BFS over reachable remaining-arrays, tracking the minimum number of
        # queries used to reach each state.  First time we reach zero is the answer.
        dist = {init: 0}
        dq = deque([init])

        while dq:
            s = dq.popleft()
            k = dist[s]
            if k == nq:
                continue
            # Which indices are covered by remaining queries k..nq-1
            fc = future_cover[k]
            # Prune states that can never reach zero (some nonzero index is never covered again)
            ok = True
            for j in range(n):
                if s[j] > 0 and j not in fc:
                    ok = False
                    break
            if not ok:
                continue
            l, r, val = queries[k]
            w = list(range(l, r + 1))
            m = len(w)
            for mask in range(1 << m):
                t = list(s)
                valid = True
                for b in range(m):
                    if (mask >> b) & 1:
                        t[w[b]] -= val
                        if t[w[b]] < 0:
                            valid = False
                            break
                if not valid:
                    continue
                t = tuple(t)
                if t in dist:
                    continue
                dist[t] = k + 1
                if t == zero:
                    return k + 1
                dq.append(t)
        return -1
