import sys

def main():
    S = sys.stdin.readline().strip()
    pos = 0
    for c in S:
        # target parity: 'i' at even index, 'o' at odd index
        target = 0 if c == 'i' else 1
        if pos % 2 != target:
            pos += 1
        pos += 1
    L = pos
    if L % 2 == 1:
        L += 1
    print(L - len(S))

if __name__ == "__main__":
    main()
