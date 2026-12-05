class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        total = s.count('1')

        # parse runs: (char, length, start_index)
        runs = []
        i = 0
        while i < n:
            j = i
            c = s[i]
            while j < n and s[j] == c:
                j += 1
            runs.append((c, j - i, i))
            i = j

        # zero-run array
        zlen = []
        zero_idx = {}  # run index -> zero-run index
        for ridx, (c, length, st) in enumerate(runs):
            if c == '0':
                zero_idx[ridx] = len(zlen)
                zlen.append(length)
        m = len(zlen)

        # prefix / suffix maxima over zlen
        pref = [0] * m
        mx = 0
        for j in range(m):
            if zlen[j] > mx:
                mx = zlen[j]
            pref[j] = mx
        suff = [0] * m
        mx = 0
        for j in range(m - 1, -1, -1):
            if zlen[j] > mx:
                mx = zlen[j]
            suff[j] = mx

        best = total
        for ridx, (c, length, st) in enumerate(runs):
            if c != '1':
                continue
            p = st
            end = st + length  # exclusive
            # valid iff surrounded by 0s in augmented string:
            # left: p > 0 (s[p-1] is '0'); right: end < n (s[end] is '0')
            if p == 0 or end >= n:
                continue

            left_run_idx = ridx - 1
            right_run_idx = ridx + 1
            lidx = zero_idx[left_run_idx]
            ridx_z = zero_idx[right_run_idx]
            big = zlen[lidx] + length + zlen[ridx_z]

            best_other = 0
            if lidx > 0 and pref[lidx - 1] > best_other:
                best_other = pref[lidx - 1]
            if ridx_z < m - 1 and suff[ridx_z + 1] > best_other:
                best_other = suff[ridx_z + 1]

            M = big if big > best_other else best_other
            cand = total - length + M
            if cand > best:
                best = cand

        return best
