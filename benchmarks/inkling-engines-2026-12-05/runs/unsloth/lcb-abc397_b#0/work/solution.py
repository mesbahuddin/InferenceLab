import sys

def main():
    S = sys.stdin.readline().strip()
    n = len(S)
    prev = 0  # position of previously placed character (1-indexed positions)
    last_pos = 0
    for c in S:
        if c == 'i':
            pos = prev + 1 if (prev + 1) % 2 == 1 else prev + 2
        else:  # 'o'
            pos = prev + 1 if (prev + 1) % 2 == 0 else prev + 2
        last_pos = pos
        prev = pos
    # final length must be even and >= last_pos
    L = last_pos if last_pos % 2 == 0 else last_pos + 1
    print(L - n)

if __name__ == "__main__":
    main()
