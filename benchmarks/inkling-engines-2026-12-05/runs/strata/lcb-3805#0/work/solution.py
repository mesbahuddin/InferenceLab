class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        # Build maximal runs of identical characters.
        runs = []  # (char, length)
        i = 0
        while i < n:
            j = i
            while j < n and s[j] == s[i]:
                j += 1
            runs.append((s[i], j - i))
            i = j

        initial = s.count('1')
        m = len(runs)
        NEG = -1

        # Prefix/suffix max of 0-run lengths (1-runs contribute NEG).
        pref = [NEG] * m
        cur = NEG
        for i in range(m):
            if runs[i][0] == '0':
                cur = max(cur, runs[i][1])
            pref[i] = cur
        suf = [NEG] * m
        cur = NEG
        for i in range(m - 1, -1, -1):
            if runs[i][0] == '0':
                cur = max(cur, runs[i][1])
            suf[i] = cur

        best = initial
        for i in range(m):
            if runs[i][0] != '1':
                continue
            if i == 0 or i == m - 1:
                continue
            if runs[i - 1][0] != '0' or runs[i + 1][0] != '0':
                continue
            len_i = runs[i][1]
            p = runs[i - 1][1]
            q = runs[i + 1][1]
            merged = p + len_i + q
            # Longest 0-run that survives the first move
            # (exclude the two neighboring 0-runs that get merged).
            left = pref[i - 2] if i - 2 >= 0 else NEG
            right = suf[i + 2] if i + 2 < m else NEG
            other = max(left, right)
            new_total = initial - len_i + max(other, merged)
            if new_total > best:
                best = new_total
        return best
