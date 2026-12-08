import sys

def main():
    s = sys.stdin.readline().strip()
    p = 0  # next pattern position; pattern[k] = 'i' if k even else 'o'
    insertions = 0
    for c in s:
        if c == 'i':
            # need an even position >= p
            if p % 2 == 1:
                insertions += 1
                p += 1
            p += 1
        else:  # 'o'
            # need an odd position >= p
            if p % 2 == 0:
                insertions += 1
                p += 1
            p += 1
    # final pattern length (p) must be even
    if p % 2 == 1:
        insertions += 1
    print(insertions)

main()