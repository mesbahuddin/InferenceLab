import sys

def main():
    S = sys.stdin.readline().strip()
    last = -1  # 0-indexed position in target "ioioio..." where previous char of S was placed
    for c in S:
        # 'i' must sit at an even position, 'o' at an odd position
        nxt = last + 1
        if (c == 'i') != (nxt % 2 == 0):
            nxt += 1
        last = nxt
    L = last + 1          # final string length is at least L
    if L % 2 == 1:
        L += 1
    print(L - len(S))

main()