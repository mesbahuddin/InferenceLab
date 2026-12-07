class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        # Augment with '1' at both ends: t = '1' + s + '1'.
        # A trade: delete one '1'-block surrounded by '0's (an internal 1-run of t),
        # then fill one '0'-block surrounded by '1's in the resulting string.
        # Deleting internal 1-run i merges its neighboring 0-runs L and R into a
        # run of length L + len_i + R, which is surrounded by 1s and can be filled.
        # Alternatively any other 0-run can be filled instead.
        ones_s = s.count('1')
        best = ones_s  # "at most one trade": skipping is always allowed

        # Collect runs of t.
        t = '1' + s + '1'
        n = len(t)
        # runs: list of (char, start, length)
        runs = []
        i = 0
        while i < n:
            j = i
            while j < n and t[j] == t[i]:
                j += 1
            runs.append((t[i], i, j - i))
            i = j

        k = len(runs)
        # runs[0] and runs[-1] are the augmented '1' runs (they start/end the string).
        # Collect all 0-run lengths with their run indices for top-3 selection.
        zeros = [(length, idx) for idx, (ch, _, length) in enumerate(runs) if ch == '0']
        # top-3 longest 0-runs (enough to dodge the 2 excluded neighbors)
        zeros.sort(reverse=True)
        top3 = zeros[:3]

        for idx in range(1, k - 1):
            ch, start, length = runs[idx]
            if ch != '1':
                continue
            prev_ch, _, prev_len = runs[idx - 1]
            next_ch, _, next_len = runs[idx + 1]
            if prev_ch != '0' or next_ch != '0':
                continue  # 1-run must be surrounded by '0's
            merged = prev_len + length + next_len  # fill option A: the merged run
            # option B: fill the longest other 0-run (excluding prev & next runs)
            excl = {idx - 1, idx + 1}
            other = -1
            for zlen, zidx in top3:
                if zidx not in excl:
                    other = zlen
                    break
            fill_gain = merged if merged > other else other
            # total ones in t after trade, minus the 2 augmented ones
            cand = (ones_s + 2) - length + fill_gain - 2
            if cand > best:
                best = cand
        return best