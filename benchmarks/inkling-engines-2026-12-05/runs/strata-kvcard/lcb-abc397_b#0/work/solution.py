import sys

def main():
    S = sys.stdin.readline().strip()
    t = 0  # current position in the target string (io)*
    ans = 0
    for c in S:
        # target[t] is 'i' if t even else 'o'
        while ('i' if t % 2 == 0 else 'o') != c:
            ans += 1
            t += 1
        t += 1
    if t % 2 == 1:
        ans += 1
    print(ans)

if __name__ == "__main__":
    main()
