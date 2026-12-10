import sys

def main():
    s = sys.stdin.read().split()
    if not s:
        return
    S = s[0]
    n = len(S)
    pos = 1
    inserts = 0
    for c in S:
        # expected char at current pos
        while ('i' if pos % 2 == 1 else 'o') != c:
            inserts += 1
            pos += 1
        pos += 1  # place c
    # need even total length
    if (pos - 1) % 2 == 1:
        inserts += 1
    print(inserts)

if __name__ == "__main__":
    main()
