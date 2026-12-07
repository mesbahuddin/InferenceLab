import sys

s = sys.stdin.readline().strip()
ans = 0
j = 0  # position in result
for c in s:
    if (j % 2 == 0 and c == 'i') or (j % 2 == 1 and c == 'o'):
        j += 1
    else:
        ans += 1
        j += 2
if (len(s) + ans) % 2:
    ans += 1
print(ans)
