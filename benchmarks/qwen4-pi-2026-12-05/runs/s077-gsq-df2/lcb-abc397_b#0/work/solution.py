import sys

def main():
    s = sys.stdin.readline().strip()
    j = 1  # position in pattern (1-indexed), expected 'i' at odd, 'o' at even
    for c in s:
        while (c == 'i') != (j % 2 == 1):
            j += 1
        j += 1
    m = j - 1  # position of last matched character
    if m % 2 == 1:
        m += 1
    print(m - len(s))

main()