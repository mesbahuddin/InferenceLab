class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        if n == 0:
            return 0

        # Build runs: list of (char, length, start, end)
        runs = []
        i = 0
        while i < n:
            j = i
            while j < n and s[j] == s[i]:
                j += 1
            runs.append((s[i], j - i, i, j))
            i = j

        ones = s.count('1')
        m = len(runs)
        if m == 0:
            return 0

        # Zero-run positions (index within runs list) and lengths
        zero_positions = []  # run indices of 0-runs
        for idx in range(m):
            if runs[idx][0] == '0':
                zero_positions.append(idx)
        zlen = [runs[idx][1] for idx in zero_positions]
        mlen = len(zlen)

        # prefix max: prefix_max[i] = max(zlen[:i]) (max over first i zero-runs)
        prefix_max = [0] * (mlen + 1)
        for i in range(mlen):
            prefix_max[i + 1] = max(prefix_max[i], zlen[i])
        # suffix max: suffix_max[i] = max(zlen[i:]) (max over zero-runs from i onward)
        suffix_max = [0] * (mlen + 1)
        for i in range(mlen - 1, -1, -1):
            suffix_max[i] = max(suffix_max[i + 1], zlen[i])

        # Map a run index to its position in the zero-run list
        zero_pos_of_run = {idx: i for i, idx in enumerate(zero_positions)}

        best = ones  # do nothing is always an option

        for idx in range(m):
            c, ln, st, en = runs[idx]
            if c != '1':
                continue
            # Need a 0-run immediately before and immediately after -> choosable 1-block
            if idx == 0 or idx == m - 1:
                continue
            if runs[idx - 1][0] != '0' or runs[idx + 1][0] != '0':
                continue

            left_zero_idx = idx - 1
            right_zero_idx = idx + 1
            leftL = runs[left_zero_idx][1]
            rightL = runs[right_zero_idx][1]

            merged = leftL + ln + rightL

            li = zero_pos_of_run[left_zero_idx]
            ri = zero_pos_of_run[right_zero_idx]

            # Other 0-runs (unchanged) exclude the two adjacent ones
            left_part = prefix_max[li]          # max of zlen[0..li-1]
            right_part = suffix_max[ri + 1]     # max of zlen[ri+1..]
            best_other = max(left_part, right_part)

            best_run = max(merged, best_other)
            total = ones + best_run - ln
            if total > best:
                best = total

        return best
