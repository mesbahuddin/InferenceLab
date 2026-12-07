class Solution:
    def maxActiveSectionsAfterTrade(self, s: str) -> int:
        n = len(s)
        # Parse s into blocks of '1's and gaps of '0's.
        # gaps[0] = leading zeros, gaps[k+1] = zeros after block k,
        # gaps[M] = trailing zeros (M = number of '1'-blocks).
        blocks = []
        gaps = [0]
        i = 0
        while i < n:
            if s[i] == '1':
                j = i
                while j < n and s[j] == '1':
                    j += 1
                blocks.append(j - i)
                gaps.append(0)
                i = j
            else:
                gaps[-1] += 1
                i += 1
        M = len(blocks)
        if M == 0:
            return 0
        ones = sum(blocks)

        # A trade removes one block of '1's surrounded by '0's (in t = '1'+s+'1',
        # i.e. a block of s not touching an end of s unless an end has a '0'),
        # then fills one block of '0's surrounded by '1's.
        # For removing block b (between gaps[b] and gaps[b+1]):
        #   - fill the merged gap  -> net gain gaps[b] + gaps[b+1]
        #   - fill best other gap -> net gain bestOther - blocks[b]
        # prefix/suffix maxima let us query the best non-adjacent gap.
        pre = [0] * (M + 1)
        suf = [0] * (M + 1)
        for k in range(M + 1):
            pre[k] = gaps[k] if k == 0 else max(pre[k - 1], gaps[k])
        for k in range(M, -1, -1):
            suf[k] = gaps[k] if k == M else max(suf[k + 1], gaps[k])

        best = 0
        for b in range(M):
            # removable iff both neighboring zero-groups are non-empty
            if b == 0 and gaps[0] == 0:
                continue
            if b == M - 1 and gaps[M] == 0:
                continue
            gain = gaps[b] + gaps[b + 1]
            other = 0
            if b >= 1:
                other = max(other, pre[b - 1])
            if b + 2 <= M:
                other = max(other, suf[b + 2])
            gain = max(gain, other - blocks[b])
            if gain > best:
                best = gain
        return ones + best