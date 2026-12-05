import sys

def main():
    s = sys.stdin.readline().strip()
    target = ['i', 'o']
    expected = 0
    skips = 0
    for ch in s:
        if ch == target[expected]:
            expected ^= 1
        else:
            skips += 1
    if (len(s) + skips) % 2 == 1:
        skips += 1
    print(skips)

main()
