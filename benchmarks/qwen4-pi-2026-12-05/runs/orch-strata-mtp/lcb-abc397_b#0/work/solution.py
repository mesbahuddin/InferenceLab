import sys
s = sys.stdin.readline().strip()
cnt = 0
exp = 'i'
for c in s:
    if c != exp:
        cnt += 1          # insert the expected char; then c matches the next expected
    else:
        exp = 'o' if exp == 'i' else 'i'
        continue
    # after insertion, c equals the flipped expected; consume c
    exp = 'i' if c == 'o' else 'o'
# final length = len(s)+cnt; if odd, add one 'o'
if (len(s) + cnt) % 2 == 1:
    cnt += 1
print(cnt)