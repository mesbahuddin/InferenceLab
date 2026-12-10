class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        run_type = []
        run_len = []
        i = 0
        while i < n:
            j = i
            c = s[i]
            while j < n and s[j] == c:
                j += 1
            run_type.append(c)
            run_len.append(j - i)
            i = j
        m = len(run_len)
        if m == 0:
            return 0

        total_ones = 0
        for t, l in zip(run_type, run_len):
            if t == '1':
                total_ones += l

        # prefix max length of '0'-runs over indices <= k (0 if none)
        prefix = [0] * m
        cur = 0
        for j in range(m):
            if run_type[j] == '0' and run_len[j] > cur:
                cur = run_len[j]
            prefix[j] = cur

        # suffix max length of '0'-runs over indices >= k (0 if none)
        suffix = [0] * (m + 1)
        cur = 0
        for j in range(m - 1, -1, -1):
            if run_type[j] == '0' and run_len[j] > cur:
                cur = run_len[j]
            suffix[j] = cur

        ans = total_ones
        for b in range(1, m - 1):
            if run_type[b] != '1':
                continue
            merged = run_len[b - 1] + run_len[b] + run_len[b + 1]
            left_max = prefix[b - 2] if b >= 2 else 0
            right_max = suffix[b + 2]  # suffix[m] == 0
            best_q = merged
            if left_max > best_q:
                best_q = left_max
            if right_max > best_q:
                best_q = right_max
            cur_val = total_ones - run_len[b] + best_q
            if cur_val > ans:
                ans = cur_val
        return ans
