import sys

def main():
    s = sys.stdin.readline().strip()
    j = 0
    ans = 0
    for c in s:
        target = 'i' if j % 2 == 0 else 'o'
        if c == target:
            j += 1
        else:
            ans += 1
            j += 2
    if j % 2 == 1:
        ans += 1
    print(ans)

main()