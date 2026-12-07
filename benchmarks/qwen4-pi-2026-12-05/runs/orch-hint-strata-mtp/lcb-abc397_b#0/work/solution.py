import sys

def main():
    s = sys.stdin.read().strip()
    expected = 'i'
    insertions = 0
    for c in s:
        if c == expected:
            expected = 'o' if expected == 'i' else 'i'
        else:
            # insert the expected char; it matches
            insertions += 1
    # result length is len(s) + insertions; if odd, add one more
    if (len(s) + insertions) % 2 == 1:
        insertions += 1
    print(insertions)

main()