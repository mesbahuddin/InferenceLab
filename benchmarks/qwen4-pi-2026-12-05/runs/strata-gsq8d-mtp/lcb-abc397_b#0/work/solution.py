import sys

def main():
    s = sys.stdin.readline().strip()
    n = len(s)
    j = 0          # pointer into S
    pos = 0        # current pattern position (0-indexed); even -> 'i', odd -> 'o'
    while j < n:
        expected = 'i' if pos % 2 == 0 else 'o'
        if s[j] == expected:
            j += 1
        pos += 1
    # pos = minimal length of pattern prefix containing S as a subsequence
    L = pos if pos % 2 == 0 else pos + 1
    print(L - n)

main()