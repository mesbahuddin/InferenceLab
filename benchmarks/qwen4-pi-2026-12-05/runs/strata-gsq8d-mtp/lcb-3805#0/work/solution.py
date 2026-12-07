class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        total_ones = s.count('1')

        # Collect maximal runs of '1's with their start/end indices.
        best_gain = 0  # gain = left zeros + right zeros of a trade
        i = 0
        while i < n:
            if s[i] == '1':
                j = i
                while j < n and s[j] == '1':
                    j += 1
                # Only runs not touching either end of s are "surrounded by 0's"
                # in the augmented string t = '1' + s + '1'.
                if i > 0 and j < n:
                    left = 0
                    k = i - 1
                    while k >= 0 and s[k] == '0':
                        left += 1
                        k -= 1
                    right = 0
                    k = j
                    while k < n and s[k] == '0':
                        right += 1
                        k += 1
                    gain = left + right
                    if gain > best_gain:
                        best_gain = gain
                i = j
            else:
                i += 1

        return total_ones + best_gain