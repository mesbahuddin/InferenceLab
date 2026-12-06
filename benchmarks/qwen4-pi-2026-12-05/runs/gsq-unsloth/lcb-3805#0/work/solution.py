class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        # Augment: t = '1' + s + '1'. A trade zeroes one maximal interior
        # run of '1's (surrounded by '0's), then fills a maximal run of '0's.
        # Zeroing an interior 1-run merges its neighboring 0-runs into one
        # big 0-block; filling that block yields a net gain equal to the sum
        # of the adjacent zero-run lengths. This always dominates filling any
        # other 0-run (every 0-run is adjacent to a 1-run, so that trade's
        # gain is <= its own zero-run length). Take the best such gain (or 0).
        t = '1' + s + '1'
        n = len(t)
        ones = s.count('1')
        best = 0
        i = 0
        while i < n:
            j = i
            while j < n and t[j] == '1':
                j += 1
            if i > 0 and j < n:  # interior run of 1s, surrounded by 0s
                li = i - 1
                while li >= 0 and t[li] == '0':
                    li -= 1
                left_zeros = i - 1 - li
                rj = j
                while rj < n and t[rj] == '0':
                    rj += 1
                right_zeros = rj - j
                gain = left_zeros + right_zeros
                if gain > best:
                    best = gain
            i = j if j > i else i + 1
        return ones + best