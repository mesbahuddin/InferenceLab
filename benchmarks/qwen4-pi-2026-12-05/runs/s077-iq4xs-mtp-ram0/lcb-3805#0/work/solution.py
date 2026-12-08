class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        ones = s.count('1')

        # Collect maximal runs of '1's in s as (start, end) inclusive indices.
        runs = []
        i = 0
        while i < n:
            if s[i] == '1':
                j = i
                while j + 1 < n and s[j + 1] == '1':
                    j += 1
                runs.append((i, j))
                i = j + 1
            else:
                i += 1

        # A trade zeroes one maximal run of '1's that is surrounded by '0's
        # (in the augmented string t = '1' + s + '1', so the run must not
        # touch either end of s), then fills a contiguous block of '0's
        # surrounded by '1's.  Filling the whole merged zero block around the
        # removed run is always optimal, gaining (left zeros + right zeros).
        best = 0
        m = len(runs)
        for k in range(m):
            a, b = runs[k]
            if a == 0 or b == n - 1:
                continue  # run touches an augmented '1' -> cannot be removed
            prev_end = runs[k - 1][1] if k > 0 else -1
            next_start = runs[k + 1][0] if k + 1 < m else n
            best = max(best, (a - prev_end - 1) + (next_start - b - 1))

        return ones + best
