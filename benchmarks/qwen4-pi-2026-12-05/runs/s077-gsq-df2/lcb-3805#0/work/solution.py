class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        t = '1' + s + '1'
        n = len(t)
        base = s.count('1')

        # collect runs
        runs = []  # (start, end_exclusive, char)
        i = 0
        while i < n:
            j = i
            c = t[i]
            while j < n and t[j] == c:
                j += 1
            runs.append((i, j, c))
            i = j

        zero_runs = [(a, b) for (a, b, c) in runs if c == '0']
        m = len(zero_runs)
        if m < 2:
            return base

        # prefix/suffix maxima of zero-run lengths over zero_runs list
        pref = [0] * (m + 1)
        suf = [0] * (m + 1)
        for idx in range(m):
            pref[idx + 1] = max(pref[idx], zero_runs[idx][1] - zero_runs[idx][0])
        for idx in range(m - 1, -1, -1):
            suf[idx] = max(suf[idx + 1], zero_runs[idx][1] - zero_runs[idx][0])

        # index of zero run preceding each 1-run
        best = 0
        zi = 0  # current zero-run index (pointer)
        for (a, b, c) in runs:
            if c == '0':
                zi += 1
                continue
            if a == 0 or b == n:
                continue  # touches augmented ends
            # zero runs on both sides: zi-1 (left) and zi (right)
            left_len = zero_runs[zi - 1][1] - zero_runs[zi - 1][0]
            right_len = zero_runs[zi][1] - zero_runs[zi][0]
            k = b - a
            # best other zero run (not the two adjacent ones)
            other = 0
            if zi - 2 >= 0:
                other = max(other, pref[zi - 1])
            if zi + 1 <= m - 1:
                other = max(other, suf[zi + 1])
            gain = max(left_len + right_len, other - k)
            if gain > best:
                best = gain
        return base + best