import sys

s = sys.stdin.readline().strip()
ans = 0
expected = 'i'
for c in s:
    if c == expected:
        expected = 'o' if expected == 'i' else 'i'
    else:
        # insert the expected char; c matches the next expected, so expected
        # toggles twice and ends up unchanged
        ans += 1
print(ans + (1 if expected == 'o' else 0))