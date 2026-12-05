S = input().strip()
ans = 0
expected = 'i'
for c in S:
    if c == expected:
        expected = 'o' if expected == 'i' else 'i'
    else:
        ans += 1
        expected = 'o' if expected == 'i' else 'i'
if (len(S) + ans) % 2 == 1:
    ans += 1
print(ans)