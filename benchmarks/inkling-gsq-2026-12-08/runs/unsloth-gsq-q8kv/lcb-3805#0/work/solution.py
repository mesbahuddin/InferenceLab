class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        # Parse runs
        runs = []  # (char, length)
        i = 0
        while i < n:
            j = i
            c = s[i]
            while j < n and s[j] == c:
                j += 1
            runs.append((c, j - i))
            i = j

        ones = sum(l for c, l in runs if c == '1')

        m = len(runs)
        # prefix/suffix maxima of zero-run lengths over the run list
        prefix_max = [0] * m
        run_zero_len = [l if c == '0' else 0 for c, l in runs]
        cur = 0
        for i in range(m):
            if run_zero_len[i] > cur:
                cur = run_zero_len[i]
            prefix_max[i] = cur
        suffix_max = [0] * m
        cur = 0
        for i in range(m - 1, -1, -1):
            if run_zero_len[i] > cur:
                cur = run_zero_len[i]
            suffix_max[i] = cur

        best = ones

        for j in range(m):
            c, L = runs[j]
            if c != '1':
                continue
            if j == 0 or j == m - 1:
                # merged with an augmented '1' at the boundary -> not surrounded by '0's
                continue
            # runs[j-1] and runs[j+1] are '0' runs (interior)
            merged = runs[j - 1][1] + L + runs[j + 1][1]
            # zero-runs other than the two adjacent to j
            other = 0
            if j >= 2:
                other = prefix_max[j - 2]
            if j + 2 <= m - 1:
                if suffix_max[j + 2] > other:
                    other = suffix_max[j + 2]
            flip = merged
            if other > flip:
                flip = other
            cand = ones - L + flip
            if cand > best:
                best = cand

        return best
