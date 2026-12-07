class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        # t = '1' + s + '1'. Every '0'-run in t is surrounded by '1's,
        # and a '1'-run is "surrounded by 0s" iff it is internal (not the
        # first/last run of t). A trade that converts internal one-run o
        # to 0s merges its neighboring zero-runs; flipping the merged
        # zero-run back to 1s yields gain = len(left zero-run) + len(right zero-run).
        # Flipping any other zero-run instead is never better, so:
        # answer = count1(s) + max(0, max gain over internal one-runs).
        n = len(s)
        t = "1" + s + "1"
        # run-length encode t
        runs = []  # (char, length)
        for c in t:
            if runs and runs[-1][0] == c:
                runs[-1][1] += 1
            else:
                runs.append([c, 1])
        ones_in_s = s.count('1')
        best = 0
        m = len(runs)
        for i in range(1, m - 1):
            if runs[i][0] == '1':
                # neighbors: runs[i-1] is a zero-run (starts with '1', ends with '1')
                gain = runs[i - 1][1] + runs[i + 1][1]
                if gain > best:
                    best = gain
        return ones_in_s + best